# 旧网址 /Itinera/

仓库从 Itinera 改名成 Itinemap 后，GitHub 会跳转仓库链接，但不会跳转网页旧地址。`Itinera/` 里的两个文件放到单独的仓库 `tantian2005.github.io` 里，接住旧地址：

- 浏览器里打开：带着 `?…` 和 `#trip=`、`#rx=` 跳到 `/Itinemap/`。两个地址是同一个域名，行程、票据、设置都在。
- 主屏幕图标打开：不跳转，在原地运行新地址的应用。iOS 每个图标的数据是分开的，离开图标自己的地址会打开另一个存储是空的浏览器，看起来像行程丢了。以后发新版，旧图标也跟着更新，这里不用再改。

不要在账号下再建名叫 `Itinera` 的仓库：建了以后旧仓库链接的跳转就失效。

## 改名当天（等 Tian 说「发布」）

1. **Tian**：在每台设备上点一次「备份」，包含票据。
2. 先在旧地址发布 1.0，确认 `/Itinera/` 是新版。这一步不能放到改名后面：0.10.2 的 `sw.js` 启用时会删掉同域名下别的应用的缓存和下载的离线地图，不要让它出现在新地址。
3. **Tian**：新建公开仓库 `tantian2005.github.io`，放进 `tools/old-address/` 里的 `.nojekyll` 和 `Itinera/`，Settings → Pages 选 main 分支。改名前它不起作用。
4. **Tian**：仓库 Settings → General → Repository name 改成 `Itinemap`；About 里的网址改成 `https://tantian2005.github.io/Itinemap/`，简介里的名字也改。
5. 等几分钟，确认 `/Itinemap/` 打开的是 1.0；没有就到 Actions 重新运行一次 Pages 部署。再确认 `/Itinera/` 会跳转，`/Itinera/sw.js` 是这里的文件。
6. **Tian**：手机从旧图标打开，确认行程和票据都在。旧图标可以一直用，不用重新添加。
7. **Tian**：Claude 项目设置里把仓库换成 `tantian2005/Itinemap`。电脑文件夹运行 `git remote set-url origin https://github.com/tantian2005/Itinemap.git`。

想换成新图标：旧图标里备份 → 用 Safari 打开新地址并添加到主屏幕 → 新图标里恢复 → 看到行程都在，再删旧图标。删图标会连它的数据一起删。

出问题时：把仓库名改回 `Itinera`，旧地址就恢复原样，数据不受影响。
