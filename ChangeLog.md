# Version & Updates

## 2026-09-27

- 新增通用 `GetInnerNodes()` 节点遍历工具；C4D 2023.x 使用 `GetChildren()` 递归获取节点，2024 及以上使用原生 `GetInnerNodes()`，各渲染器可复用。

## 2026-09-05

- 修复 Redshift 灯光组设置误改同类型的其他 AOV；保留列表顺序，以类型和名称匹配传入的副本，歧义时明确报错。
- 修复灯光组部分重名误匹配和重复追加；支持换行分隔名称，保留名称中的有效空格。

## Unreleased

- 修复 Redshift 代理导出忽略保存失败并误操作场景已有代理的问题；现在验证导出文件和新建代理，只返回实际插入的代理对象。
- Extend Corona ArrangeHelper with active widget inspection and preview/body visibility toggles for renderer-specific NodeFlow menus.
- Fix Corona OpenNodeEditor to set the document active material before opening the editor.
- Use Corona's actual node editor command ID (1040908) consistently when opening the Corona editor.
- 修复 Redshift AOV 更新对 RSAOV 对象参数不生效及更新后改变 AOV 顺序的问题。
- 扩展 PBR 命名识别，支持 Poliigon 的 COL/NRM/RGH、Poly Haven 的 nor_gl/nor_dx、Megascans 的 dsp，以及常见 Cargo 资源后缀。
- 添加 Renderer 发布打包脚本，生成 `dist/Renderer.zip`，并使用 `Renderer/` 作为压缩包内的顶层目录。
- 发布包自动排除 `.git`、`__pycache__`、`tests` 和 `versions` 文件夹，以及 Python 字节码文件。

- ### 0.1.0
  - old library called **renderEngine**

- ### 1.0.0
  - Rename **renderEngine** to **Renderer**
  - Change the main structure to **Renderer** for more easily import and use.
  - Add a class **EasyTransaction** for more easily manage our node graph
  - Rename some class and methods might not matched with old version.
  - Add plugins check, if the renderer plugin is not installed, the library will not be loaded.

- ### 1.0.1
  - Chnage the host object of AOVHelper to VideoPost(from document)
  - Add methods to modify octane light mask on octane tag
  - Fix some hint
  - Fix Octane Scene parameter
  - Update the example of AOVHelper
- ### 1.0.2
  - Add **Vray** class
  - Add **Corona** class
  - Change VideoPost Helper __init__ parameter doc to vp
  - minior fixes
- ### 1.0.3
  - Add **GetPortRealName** to fit the 2024.4.0 version.
  - Add **CheckArgType** and **CheckArgCallback** decorator
  - add some documents
- ### 1.0.4
  - fix typing error
  - fix **Vray** import error
- ### 1.0.5
  - Add **AOV** to **Vray**, you can modify aovs like other libs now.
  - Add **custom id** to Vray, you can check this to avoid anosing id work.

- ### 1.0.6
  - Add **ConverterPorts** and add methods into **NodeGraghHelper**.
  - Add **AddShaderAfter** to **NodeGraghHelper**.
  - Add **IsUnique** to Octane to compare shaders
  - some fixes
- ### 1.0.7
  - Add **MaterialMaker** and add methods into **PBRPackage**.
  - Fix some ids and json data
  - some fixes
- ### 1.0.8
  - some fixes
- ### 1.0.9
  - Add Basic **CentiLeo** Material support
- ### 1.1.0
- Add short name match to **GetPort**, we can use "base_color" or full idto get the port.
- Add some version checks.
- split render engine to **aov**, **material**, **scene**.
- Add **HidePreivew** method to **NodeGraphHelper**.
- ### 1.1.1
  - Add package-level recursive reload support, so `reload(Renderer)` also reloads loaded `Renderer.*` submodules.
- ### 1.1.2
  - Fix `MaterialMaker` direct PBR material creation when both roughness and glossiness are provided.
  - Fix Redshift glossiness mode port from refraction glossiness to reflection glossiness.
  - Fix Octane direct PBR albedo texture creation typo.
- ### 1.1.3
  - 修复 `ChangeRenderer` 切换渲染器后未返回 VideoPost 的问题，并参考 Maxon 官方做法清理不兼容的 VideoPost。
  - 修复 Octane/Redshift/Arnold 场景工具中误用 `InsertObject` 返回值的问题。
  - 修复 Octane ORBX 加载器引用未定义 `Renderer` 的问题，并返回创建的代理对象。
  - 修复 Arnold `SceneHelper` 默认参数过早绑定活动文档的问题。
  - 修复 `Renderer.__init__` 中已确认语义的乱码中文注释。
  - 优化 `NodeGraghHelper.AddShaderAfter`，在调试模式下记录自动插入节点失败原因。
---
- ### 1.1.4
  - Fix `GetPBRImages` path handling so string and `Path` inputs both work when scanning package subfolders.
  - Improve PBR package name matching for mixed-case names and normalized separators.
  - Detect `normaldx` and `normalgl` normal map tokens.
  - Fix `PBRPackage.to_dict` return typing.
- ### 1.1.5
  - PBR material creators now limit preview size to 64x64 before insert/activate, so 4K TIFF/EXR sets no longer freeze Cinema 4D.
  - Remove duplicate undo and forced `material.Update(True, True)` from package and description PBR creation.
  - 修复 `NodeGraghHelper.GetPort` 未指定 `port_id` 时因 `None` 调用 `.lower()` 报错的问题。
  - 修复 `NodeGraghHelper.GetConnectedPorts` 端口类型判断的永真式逻辑错误（`or` 应为 `and`），此前该方法始终直接返回 `None`。
  - 修复 `NodeGraghHelper.AddShaderAfter` 在未指定 `new_input` 且需自动查找输入端口分支下 `port_in` 未定义导致的 `UnboundLocalError`。
  - 修复 `TextureHelper.GetAsset` 资产有效性判断取反的问题。
  - 修复 `TextureHelper.GetAllTexturePaths` 收集资产贴图时引用未赋值变量 `name` 导致的 `NameError`。
  - 修复 `CheckArgCallback` 装饰器对无默认值参数比较类型不匹配导致的 `TypeError`。
  - 修复 `_description_helper.NODESPACE_INDEX` 缺少 CentiLeo 节点空间，及两处按值索引列表写反的问题。
  - `EasyTransaction.__init__` 新增可选参数 `nodespaceId`（默认行为不变），修复 `rebuild_image_path` 调用时因缺少该参数报错的问题。
  - 修复 Corona `OpenNodeEditor` 引用未导入的 `Renderer.ID_MATERIAL_MANAGER` 导致的 `NameError`。
  - 修复 Corona/Octane `MaterialHelper.SetMaterial` 调用 `IsCoronaMaterial`/`IsOctaneMaterial` 时漏传 `material` 参数的问题。
  - 修复 Octane `SetOctaneDialogOpened` 缺少 `nonlocal` 声明导致对话框已打开状态无法正确记录的问题。
  - 修复 Octane `create_aov_shader` 传入空字符串 `aov_name` 时未回退到默认符号名的问题。
  - 修复 Redshift `update_aov` 使用 `list.remove()` 返回值（均为 `None`）拼接 AOV 列表，导致提交给 `RendererSetAOVs` 的列表被污染的问题。
  - 修复 Redshift `SceneHelper.add_light_modifier` 在 `seed` 非零分支调用不存在的 `NodeGraghHelper.generate_random_color` 导致的 `AttributeError`。
  - 修复 Redshift `MaterialHelper.Create` 版本号按字符串而非数值比较的问题（新增 `_parse_version`），避免多位版本号（如 2026.10.0）比较结果错误，以更好适配不同 Redshift 版本。
  - 收紧 Redshift 版本获取处的裸 `except`，改为 `except Exception`，避免掩盖非预期错误。
  - 修复 Arnold `remove_last_aov`/`remove_aov_type` 在未找到对应 AOV 时未做空值检查即调用 `.Remove()` 导致的 `IndexError`/`AttributeError`。
  - 创建 PBR 颜色贴图始终使用 `color_mode`，不再插入 Scalar Ramp 把颜色变成灰度。
  - 识别 `specularlevel`、`scatteringweight` 等 GSG 通道名，并跳过 preview 图；通道检测优先使用文件名末尾的通道词。
  - PBR 通道识别对齐 RSBumpMap：单词边界匹配、最靠后且最长关键词优先；创建器的颜色和粗糙度树默认只接 Color Correct，不再插入 Ramp。
- ### 1.1.6
  - 新增节点自动排列与对齐：`Renderer.utils.node_arrange` 共享分层流向布局引擎（分层、对齐、等间距分布）。
  - 新增 `Renderer.Octane.ArrangeHelper`（也可用 `Octane.ArrangeMaterial` / `Octane.AlignMaterial` 便捷函数）：写入 OC 节点位置并触发 99011 刷新打开中的节点编辑器，支持 Arrange / Align / Distribute / GetNodePosition / SetNodePosition。
  - 新增 `Renderer.Corona.ArrangeHelper`（也可用 `Corona.ArrangeMaterial` / `Corona.AlignMaterial`）：基于 Corona 节点编辑器视图（CNodeSystemViews 分支）与节点控件读写真实布局，ID 对齐 `plugins/Corona/res/nodesystem.h`，另提供控件隐藏主体/预览等属性便捷方法；材质未在 Corona 节点编辑器打开过时优雅跳过。
  - `Octane.MaterialHelper` / `Corona.MaterialHelper` 新增 `ArrangeNodes`、`AlignNodes` 等便捷方法。
  - PBR 贴图识别对齐 `rsbumpmap_settings.json`：补充 `n`/`em`/`trans`/`anisolevel`/`flowmap` 等 RSBumpMap 通道词；coat 与 anisotropy 拆分为细粒度槽位（`coat_normal`、`coat_roughness`、`coat_weight`、`coat_bump`、`anisotropy_angle`）；匹配规则改为"结束位置最靠后优先、同位置取最长关键词"，修复 `coat_normal`、`coat_roughness` 等复合词被 `normal`/`roughness` 抢占的问题；`edgetint` 归入 specular。
  - tests/04_arrange_basic.py 新增排列/对齐集成测试。
- ### 1.1.7
  - 修复 Corona 节点编辑器视图枚举：按 Corona 官方论坛示例使用 GetBranchInfo(0)。
  - Corona 节点控件的位置、链接和显示属性改用标准 GetParameter / SetParameter 访问，支持读取活动节点的 BIT_ACTIVE 状态。
- __coming soon...__

- Add packed ARM/ORM channel mapping metadata for material creation: R=AO, G=roughness, B=metalness, allowing renderer makers to insert channel extraction nodes.
- 修正 ARM/ORM 展开接口，显式返回贴图路径与通道，避免渲染器误将打包贴图作为完整颜色纹理使用。
- Redshift PBR 材质创建支持 ARM/ORM：自动创建 rscolorsplitter，并将 R/G/B 分别连接到 AO、粗糙度和金属度端口。
