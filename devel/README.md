# 文档构建与发布

在仓库根目录使用 GNU Make。也可通过 `make -C devel <目标>` 调用。
构建产物放在 `build/`，不会自动提交或推送。

## HTML 与标签

需要 Python 3、Perl 和 Vim。Perl 转换器使用标准模块
`Text::Tabs`、`Encode` 和 `Getopt::Long`。

- `make html` 生成 `build/html/` 下的 HTML、CSS 和 JavaScript。
- `make check` 构建 HTML，检查页面、资源和帮助标签。
- `make tags` 使用 Vim 重新生成并覆盖 `doc/tags-cn`。修改标签后运行。
- `make clean` 删除本工具在 `build/` 中生成的目录和发布产物。

## PDF

需要 C 编译器、XeLaTeX 及模板使用的 LaTeX 宏包。推荐安装
`latexmk`，没有时会重复运行 XeLaTeX。中文字体需要
Noto Sans Mono CJK SC。参考手册对部分其他文字提供字体回退，
建议安装 DejaVu Sans 和 Noto Sans Thai。

- `make html2lex` 编译 `build/tools/html2lex`。可用 `CC`、`CFLAGS` 指定编译参数。
- `make tex` 生成 `build/pdf/*.tex`。
- `make pdf` 生成参考手册和用户手册 PDF。
- `make pdf-release` 将 PDF 复制到 `build/releases/`，文件名包含版本号。

HTML 转 TeX 的诊断保存在 `build/pdf/*-convert.log`。XeLaTeX
回退模式的日志位于 `build/pdf/*-xelatex.log`。旧转换器可能报告
链接或标记问题，发布 PDF 前应检查日志和成品。

## 发布包和旧站点

- `make tarball` 生成带版本号的 tar.gz，需要 Vim。
- `make installer` 使用 NSIS 的 `makensis` 生成 Unicode 安装程序。
- `make installer-ansi` 生成旧版 ANSI 安装程序。
- `make package` 构建 tar.gz 和 Unicode 安装程序。
- `make release` 同时构建安装包和 PDF 发布产物。
- `make website` 生成旧 SourceForge 站点到 `build/website/`。
- `make changelog` 从 Git 历史重新生成仓库根目录的 `ChangeLog`。

## 发布

以下目标会通过 `scp` 上传文件。需显式设置目标目录，远端目录应已存在。

```sh
SF_WEB_DEST=user@web.sourceforge.net:/home/project-web/vimcdoc/htdocs make publish-html
SF_WEB_DEST=user@web.sourceforge.net:/home/project-web/vimcdoc/htdocs make publish-website
SF_RELEASE_DEST=user@frs.sourceforge.net:/home/frs/project/vimcdoc make publish-release
```

`make publish` 依次执行上述三个发布目标，需要设置两个目标变量。

GitHub Pages 的现有分支发布流程可使用
`devel/tools/checkin.sh '提交说明'`。该脚本会提交已跟踪的变更、
推送当前分支，并更新和推送 `gh-pages`。运行前请核对工作区。
