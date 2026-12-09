# 就近居住（Home Near Work）—— 鼠宝小镇 Whiskerwood mod

[English](README.md)

让鼠民住得离自己的工作地点更近，少走冤枉路。游戏自带的分房不会参考工作地点，鼠民换了工作也不会搬家；这个 mod 会自动把住所调整到离工位更近的地方。

- Steam 创意工坊：https://steamcommunity.com/sharedfiles/filedetails/?id=3820097130
- 已在游戏版本 0.7.209.0 和 0.7.213.0 上测试
- 支持简体中文和英文

## 换房规则

- **什么时候执行**：读档完成时一次，之后每天早上（新的一天开始约 20 秒后）一次。在「设置 → 模组」里把「就近居住」切到 Off 再切回 On，可以立即执行一次。
- **搬进空房**：如果有空床位的房子离鼠民的工位至少近 6 个方块，并且住房等级不低于现在的家，就搬过去。
- **互换住所**：两只鼠民交换后两边都不会变远，并且合计至少近 12 个方块，才会互换；只在住房等级相同的房子之间互换。
- **不动的鼠民**：玩家手动指定过住所的、没有工作的、此刻正在家里的、带「独居」或「打鼾」特性的；也不会把别人搬进住着独居或打鼾鼠民的房子。
- **保证**：不会降低住房等级，不会让任何鼠民的通勤变远。
- 距离按房子与工作建筑之间的直线距离计算，1 个方块 = 50 个游戏单位。

每一次搬家和互换都会写进 `%LOCALAPPDATA%\Whiskerwood\Saved\Logs\modlog.txt`（以 `[HomeNearWork]` 开头：`move` 搬家、`swap` 互换、`verify` 核对，以及 `houses= movable= moves= swaps=` 汇总）。

## 安装

在 Steam 创意工坊订阅；或者从 [Release](../../releases) 下载 `HomeNearWork.pak` 和 `HomeNearWork.uplugin`，放进 `%LOCALAPPDATA%\Whiskerwood\Saved\mods\HomeNearWork\`。两种方式不要同时用。

## 实现原理

游戏没有对外提供"分配住所"的函数，所以 mod 直接修改游戏用来记录住房的数据：

- `APrototype_Agent.m_state.Home`：鼠民的家（`UHouse` 组件）
- `UHouse.m_bedSlots[]`：`FHouseSlot { isPermenantReservation, reservingAgent, isAgentPresent }`
- `APrototype_Agent::GetWorkplace()`：鼠民的工作地点

搬家时清空旧床位、把鼠民写进新床位，再修改 `m_state.Home`。每轮开始前，mod 会检查上一轮的改动有没有被游戏保留，写出 `verify previous moves kept=X/Y`。

## 仓库结构

| 路径 | 内容 |
|---|---|
| `Content/Mods/HomeNearWork/` | mod 资产（`BP_MapLoad`、`BP_MainMenuLoad`、`PAL_HomeNearWork`）和 `HomeNearWork.uplugin` |
| `tools/` | 生成蓝图用的脚本，以及打包、上传工具 |
| `workshop/` | 工坊中英文说明和封面图 |

## 从源码构建

1. 搭好官方 modkit：https://github.com/Whiskerwood-Modding/Whiskerwood-Project（定制版 UE 5.8）。引擎的预编译库需要 MSVC 14.44 或更新版本。
2. 把 `Content/Mods/HomeNearWork` 复制到 modkit 的 `Content/Mods/` 下。
3. 住房相关字段在游戏的反射数据里是 `BlueprintReadOnly`，蓝图写不了。打开编辑器之前先运行 `tools/patch_jmap.py <原 jmap.gz> <Content/DynamicClasses/...jmap.gz>`，去掉这几个字段的只读标志（运行时不检查这个标志）。
4. 打开项目，可以直接编辑现有资产。如果想用脚本重新生成逻辑：
   - 用 `-ExecCmds="ModelContextProtocol.StartServer,py <仓库>/tools/ue_watcher.py"` 启动编辑器（UE 5.8 自带的 MCP 服务器，加一个小的 Python 收件箱）；
   - `python tools/uerun.py tools/job_helpers.py` 建出读写游戏字段的辅助函数；
   - `python tools/build_mapload.py` 和 `python tools/build_mainmenu.py` 通过编辑器的蓝图 DSL 写入其余逻辑。
5. 用 modkit 的「Cook & Install」打包，或者照 modkit 的 `ModActions.cpp` 运行 `RunUAT BuildCookRun`。本 mod 的分块编号是 42（`pakchunk42-Windows.pak` 改名为 `HomeNearWork.pak`）。

脚本里的路径按 Windows 写，请按自己的环境调整。`tools/workshop_upload.py` 是作者自己的上传工具（通过已登录的 Steam 客户端调用 Steamworks UGC），只有发布你自己的工坊条目时才需要。

## 参与贡献

欢迎在工坊评论区或 GitHub Issues 反馈问题，最好附上 `[HomeNearWork]` 开头的日志。也欢迎提交 Pull Request。

## 许可证

MIT，见 [LICENSE](LICENSE)。使用 Whiskerwood 官方 modkit 制作：https://github.com/Whiskerwood-Modding/Whiskerwood-Project。Whiskerwood 是其所有者的商标，本项目与其无关联。
