# 改名和换网址

仓库从 Itinera 改名成 Itinemap，网址从 `/Itinera/` 换到 `/Itinemap/`。**旧网址不保留**（Tian，2026-12-24）：不建 `tantian2005.github.io` 仓库，改名后旧网址和旧的分享链接打不开。

模拟过改名以后会怎样：

- 浏览器：两个网址是同一个域名，行程、票据、设置都在，直接打开新网址就行。
- 旧主屏幕图标：靠存在手机上的文件还能打开，行程和票据都在，但不再更新。iOS 每个图标的数据是分开的，新图标里是空的，要用备份搬过去。

不要在账号下再建名叫 `Itinera` 的仓库：建了以后旧仓库链接的跳转就失效。

## 改名当天（等 Tian 说「发布」）

1. **Tian**：手机从旧图标打开，备份，勾上「包含票据」，存到「文件」。
2. 先在旧网址发布 1.0，确认 `/Itinera/` 是新版。这一步不能放到改名后面：0.10.2 的 `sw.js` 启用时会删掉同域名下别的应用的缓存和下载的离线地图，不要让它出现在新网址。
3. **Tian**：仓库 Settings → General → Repository name 改成 `Itinemap`；About 里的网址改成 `https://tantian2005.github.io/Itinemap/`，简介里的名字也改。
4. 等几分钟，确认 `/Itinemap/` 打开的是 1.0；没有就到 Actions 重新运行一次 Pages 部署。
5. **Tian**：手机用 Safari 打开新网址，添加到主屏幕，从新图标打开，恢复备份。行程、票据、记的钱都在，再删旧图标。删图标会连它的数据一起删。离线地图要重新下载，外观、常用货币等设置要重新选。
6. **Tian**：Claude 项目设置里把仓库换成 `tantian2005/Itinemap`。电脑文件夹运行 `git remote set-url origin https://github.com/tantian2005/Itinemap.git`。

出问题时：把仓库名改回 `Itinera`，旧网址就恢复原样，数据不受影响。

## 这个文件夹里的 `Itinera/`

以后想让旧网址继续可用时再用：把 `.nojekyll` 和 `Itinera/` 放进公开仓库 `tantian2005.github.io`，浏览器会跳到新网址，旧图标会在原地运行新版。现在不用。
