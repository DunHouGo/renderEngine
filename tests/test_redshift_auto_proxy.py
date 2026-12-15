"""Verify Redshift proxy export guards without launching Cinema 4D."""

from __future__ import annotations

import ast
import builtins
from pathlib import Path
from types import SimpleNamespace
from typing import Any
import unittest
from unittest.mock import Mock


ROOT = Path(__file__).resolve().parents[1]
AUTO_PROXY_SOURCES = (
    ROOT / "Redshift" / "scene.py",
    ROOT / "versions" / "renderEngine" / "redshift" / "redshift_helper.py",
)
PROXY_ID = 1038649


class FakeObject:
    """Represent a document object for isolated helper execution."""

    next_guid: int = 1

    def __init__(self, type_id: int | None = None, name: str = "Object") -> None:
        """Create a mock scene object with a unique document identifier."""
        self.type_id = type_id
        self.name = name
        self.guid = FakeObject.next_guid
        FakeObject.next_guid += 1
        self.document: FakeDocument | None = None
        self.matrix: Any = None
        self.active = True
        self.removed = False
        self.set_mg_calls = 0

    def CheckType(self, type_id: int) -> bool:
        """Return whether this object has the requested type."""
        return self.type_id == type_id

    def GetGUID(self) -> int:
        """Return this object's unique identifier."""
        return self.guid

    def GetNext(self) -> FakeObject | None:
        """Return the next object at the document root."""
        if self.document is None:
            return None
        return self.document.GetNextRootObject(self)

    def GetClone(self) -> FakeObject:
        """Return an unattached clone of this object."""
        clone = FakeObject(self.type_id, self.name)
        clone.matrix = self.matrix
        return clone

    def GetMg(self) -> Any:
        """Return this object's matrix value."""
        return self.matrix

    def SetMg(self, matrix: Any) -> None:
        """Set this object's matrix and record the call."""
        self.matrix = matrix
        self.set_mg_calls += 1

    def GetName(self) -> str:
        """Return this object's name."""
        return self.name

    def SetName(self, name: str) -> None:
        """Set this object's name."""
        self.name = name

    def DelBit(self, bit: int) -> None:
        """Clear the active bit used by the test document."""
        self.active = False

    def Remove(self) -> None:
        """Remove this object from its test document."""
        self.removed = True
        if self.document is not None:
            self.document.RemoveObject(self)


class FakeDocument:
    """Provide the document operations used by ``auto_proxy``."""

    def __init__(self, roots: list[FakeObject], save_document: Mock) -> None:
        """Create a document with the supplied root objects and exporter."""
        self.roots = roots
        self.active_objects = [obj for obj in roots if obj.active]
        self.save_document = save_document
        self.undo_records: list[tuple[int, FakeObject]] = []
        for obj in roots:
            obj.document = self

    def GetFirstObject(self) -> FakeObject | None:
        """Return the first root object."""
        return self.roots[0] if self.roots else None

    def GetNextRootObject(self, obj: FakeObject) -> FakeObject | None:
        """Return the next root object after ``obj``."""
        index = self.roots.index(obj)
        return self.roots[index + 1] if index + 1 < len(self.roots) else None

    def InsertObject(
        self,
        obj: FakeObject,
        pred: FakeObject | None = None,
        checknames: bool = False,
    ) -> bool:
        """Insert an object at the root or after the supplied predecessor."""
        if pred is None:
            self.roots.insert(0, obj)
        else:
            self.roots.insert(self.roots.index(pred) + 1, obj)
        obj.document = self
        return True

    def RemoveObject(self, obj: FakeObject) -> None:
        """Detach an object from the document root."""
        self.roots.remove(obj)
        obj.document = None
        if obj in self.active_objects:
            self.active_objects.remove(obj)

    def AddUndo(self, undo_type: int, obj: FakeObject) -> bool:
        """Record an undo action for assertions."""
        self.undo_records.append((undo_type, obj))
        return True

    def GetActiveObjects(self, flags: int) -> list[FakeObject]:
        """Return the current active test objects."""
        return list(self.active_objects)

    def SetSelection(self, obj: FakeObject) -> None:
        """Select one object in the test document."""
        for active_obj in self.active_objects:
            active_obj.active = False
        obj.active = True
        self.active_objects = [obj]


def load_auto_proxy(source_path: Path) -> Any:
    """Compile the actual ``auto_proxy`` method with isolated C4D objects."""
    tree = ast.parse(source_path.read_text(encoding="utf-8-sig"))
    scene_class = next(
        node for node in tree.body
        if isinstance(node, ast.ClassDef) and node.name == "SceneHelper"
    )
    method = next(
        node for node in scene_class.body
        if isinstance(node, ast.FunctionDef) and node.name == "auto_proxy"
    )
    module = ast.Module(body=[method], type_ignores=[])

    plugin = Mock()
    plugin.Message.side_effect = lambda message, data: data.update(imexporter={}) or True
    document = FakeDocument([], Mock(return_value=True))

    class FakePath:
        """Answer output file checks without touching the disk."""

        isfile = staticmethod(lambda path: document.file_exists)
        getsize = staticmethod(lambda path: document.file_size)
        exists = staticmethod(lambda path: False)
        join = staticmethod(lambda *parts: "\\".join(parts))

    c4d = SimpleNamespace(
        BaseObject=FakeObject,
        Matrix=lambda: "identity",
        plugins=SimpleNamespace(
            FindPlugin=lambda plugin_id, *args, **kwargs: (
                plugin if plugin_id in {20, 7100} else None
            )
        ),
        documents=SimpleNamespace(SaveDocument=lambda *args: document.save_document(*args)),
        PLUGINTYPE_ANY=1,
        PLUGINTYPE_SCENESAVER=2,
        MSG_RETRIEVEPRIVATEDATA=3,
        REDSHIFT_PROXYEXPORT_ANIMATION_RANGE=4,
        REDSHIFT_PROXYEXPORT_ANIMATION_RANGE_CURRENT_FRAME=5,
        REDSHIFT_PROXYEXPORT_AOV_DEFAULT_BEAUTY=6,
        REDSHIFT_PROXYEXPORT_EXPORT_LIGHTS=7,
        REDSHIFT_PROXYEXPORT_OBJECTS=8,
        REDSHIFT_PROXYEXPORT_OBJECTS_SELECTION=9,
        REDSHIFT_PROXYEXPORT_ORIGIN=10,
        REDSHIFT_PROXYEXPORT_ORIGIN_WORLD=11,
        REDSHIFT_PROXYEXPORT_AUTOPROXY_CREATE=12,
        REDSHIFT_PROXYEXPORT_REMOVE_OBJECTS=13,
        SAVEDOCUMENTFLAGS_DONTADDTORECENTLIST=14,
        UNDOTYPE_NEWOBJ=15,
        UNDOTYPE_DELETEOBJ=16,
        UNDOTYPE_BITS=17,
        UNDOTYPE_CHANGE=18,
        BIT_ACTIVE=19,
    )
    namespace = {
        "__builtins__": {
            **vars(builtins),
            "__import__": lambda name, *args, **kwargs: (
                SimpleNamespace(Frsproxyexport=7100)
                if name == "redshift"
                else builtins.__import__(name, *args, **kwargs)
            ),
        },
        "c4d": c4d,
        "os": SimpleNamespace(path=FakePath, makedirs=Mock()),
        "redshift": SimpleNamespace(Frsproxyexport=7100),
        "ID_REDSHIFT": 20,
        "ID_REDSHIFT_PROXY": PROXY_ID,
    }
    exec(compile(ast.fix_missing_locations(module), str(source_path), "exec"), namespace)
    namespace["test_document"] = document
    return namespace["auto_proxy"]


class RedshiftAutoProxyTests(unittest.TestCase):
    """Existing proxies remain unchanged across export success and failure."""

    def setUp(self) -> None:
        """Load both supported implementations for the same regression cases."""
        self.sources = AUTO_PROXY_SOURCES

    def test_failed_save_does_not_mutate_existing_first_proxy(self) -> None:
        """A failed export removes partial proxies and preserves existing roots."""
        for source_path in self.sources:
            with self.subTest(source=source_path.name):
                auto_proxy = load_auto_proxy(source_path)
                document = auto_proxy.__globals__["test_document"]
                existing_proxy = FakeObject(PROXY_ID, "Existing Proxy")
                node = FakeObject(name="Source")
                partial_proxy = FakeObject(PROXY_ID, "Partial Proxy")

                def fail_save(document: FakeDocument, *args: Any) -> bool:
                    document.InsertObject(partial_proxy)
                    return False

                document.roots[:] = [existing_proxy, node]
                document.active_objects = [node]
                document.save_document.side_effect = fail_save
                existing_proxy.document = document
                node.document = document
                partial_proxy.document = None
                document.file_exists = False
                document.file_size = 0

                with self.assertRaisesRegex(RuntimeError, "export failed"):
                    auto_proxy(SimpleNamespace(doc=document), node, "proxy.rs")

                self.assertEqual(document.roots, [existing_proxy, node])
                self.assertTrue(partial_proxy.removed)
                self.assertFalse(existing_proxy.removed)
                self.assertEqual(existing_proxy.set_mg_calls, 0)

    def test_success_returns_the_inserted_proxy_clone(self) -> None:
        """The existing first proxy is retained while the new proxy is returned."""
        for source_path in self.sources:
            with self.subTest(source=source_path.name):
                auto_proxy = load_auto_proxy(source_path)
                document = auto_proxy.__globals__["test_document"]
                existing_proxy = FakeObject(PROXY_ID, "Existing Proxy")
                node = FakeObject(name="Source")
                generated_proxy = FakeObject(PROXY_ID, "Exported Proxy")
                document.roots[:] = [existing_proxy, node]
                document.active_objects = [node]
                existing_proxy.document = document
                node.document = document
                document.file_exists = True
                document.file_size = 128

                def save_success(target: FakeDocument, *args: Any) -> bool:
                    target.InsertObject(generated_proxy)
                    return True

                document.save_document.side_effect = save_success
                result = auto_proxy(SimpleNamespace(doc=document), node, "proxy.rs")

                self.assertIs(result, document.roots[-1])
                self.assertTrue(result.CheckType(PROXY_ID))
                self.assertEqual(document.roots[0], existing_proxy)
                self.assertFalse(existing_proxy.removed)
                self.assertEqual(existing_proxy.set_mg_calls, 0)
                self.assertTrue(generated_proxy.removed)

    def test_save_exception_removes_partial_proxy(self) -> None:
        """An exporter exception removes newly created proxies and preserves old ones."""
        for source_path in self.sources:
            with self.subTest(source=source_path.name):
                auto_proxy = load_auto_proxy(source_path)
                document = auto_proxy.__globals__["test_document"]
                existing_proxy = FakeObject(PROXY_ID, "Existing Proxy")
                node = FakeObject(name="Source")
                partial_proxy = FakeObject(PROXY_ID, "Partial Proxy")
                document.roots[:] = [existing_proxy, node]
                document.active_objects = [node]
                existing_proxy.document = document
                node.document = document
                document.file_exists = False
                document.file_size = 0

                def fail_save(target: FakeDocument, *args: Any) -> bool:
                    target.InsertObject(partial_proxy)
                    raise OSError("simulated exporter failure")

                document.save_document.side_effect = fail_save
                with self.assertRaisesRegex(RuntimeError, "export failed") as caught:
                    auto_proxy(SimpleNamespace(doc=document), node, "proxy.rs")

                self.assertIsInstance(caught.exception.__cause__, OSError)
                self.assertEqual(document.roots, [existing_proxy, node])
                self.assertTrue(partial_proxy.removed)
                self.assertFalse(existing_proxy.removed)

    def test_invalid_export_file_removes_new_proxy(self) -> None:
        """A successful save without usable data does not leave a broken proxy."""
        for source_path in self.sources:
            with self.subTest(source=source_path.name):
                auto_proxy = load_auto_proxy(source_path)
                document = auto_proxy.__globals__["test_document"]
                existing_proxy = FakeObject(PROXY_ID, "Existing Proxy")
                node = FakeObject(name="Source")
                generated_proxy = FakeObject(PROXY_ID, "New Proxy")
                document.roots[:] = [existing_proxy, node]
                document.active_objects = [node]
                existing_proxy.document = document
                node.document = document
                document.file_exists = True
                document.file_size = 0

                def save_empty(target: FakeDocument, *args: Any) -> bool:
                    target.InsertObject(generated_proxy)
                    return True

                document.save_document.side_effect = save_empty
                with self.assertRaisesRegex(RuntimeError, "valid file"):
                    auto_proxy(SimpleNamespace(doc=document), node, "proxy.rs")

                self.assertEqual(document.roots, [existing_proxy, node])
                self.assertTrue(generated_proxy.removed)
                self.assertFalse(existing_proxy.removed)


if __name__ == "__main__":
    unittest.main()
