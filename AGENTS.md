# AGENTS.md

路书 Itinemap：单文件静态网页（`index.html`），没有构建步骤。改完跑 `python tools/lint.py` 和 `node tools/run_tests.mjs`（CI 也跑），两项都要通过；报错信息里写了怎么改。

- 用中文回复用户。
- 只有用户说「发布」才发版：先说版本号，再用 `python tools/release.py x.y.z`。
- 官方攻略的源文件是 `tools/guides.py`，不要用用户自己的行程；改了坐标用 `tools/verify_guides.py` 核对。
- 界面文案尽量少：不加说明文字和口号，保留无障碍标签。
- 新规则能写成检查就写进 `tools/lint.py` 或 `tests.html`，不要写进这份文件。
