# Ebook to Chinese Skill · 外文电子书汉译与校勘

[English](README.md) · [AI 入口](skills/ebook-to-chinese/SKILL.md) · [MIT 许可证](LICENSE)

面向中文译著的可移植 AI 技能。可以从外文原著开始汉译，也可以拿已有中文译本与原作对读，查找误译和删节，按需校注、修订、补译、润色，制作并检查中文 EPUB。

你可以只做其中一步，例如核对一段译文、恢复扫描页的段落，或检查封面和扉页。源语言取决于 AI 和工具的能力，目标语言始终是中文。读者偏好由独立配置文件管理，工作流升级时可以继续使用自己的配置。

## 让 AI 接手

把仓库交给能读取文件的 AI，或将 [ebook-to-chinese](skills/ebook-to-chinese/) 整个目录放到宿主支持的技能目录。示例请求可直接使用。

> 先读 skills/ebook-to-chinese/SKILL.md，再按需读取引用文件。按默认配置校订原译。原文为 “Solo dos barcos regresaron.”，原译为“所有船都回来了。”只改明确的语义错误，说明依据。

预期会保留“只有”和“两艘”两个信息。换成实际书稿时，给出输入文件、工作范围、允许改动及交付形式即可。

> 对照我提供的外文原作和中译本，核对全书正文、图注和原注。保留已出版译文，在问题位置加简短校注。先给我一节试样，暂不制作全书。

> 只读检查我提供的 EPUB。核对书架封面、书内封面和扉页。列出结构问题及仍需在设备上验证的项目，不改文件。

## 选择自己的偏好

[默认配置](skills/ebook-to-chinese/assets/default.json) 体现一种克制的编辑方式。明确的语义偏差局部纠正，合理歧义保留，沿用中文底稿的分段和已有外文括注，制作电子书时尽量保留原有设计。用户明确要求只校注时，正文保持原样。

把配置复制到仓库外，按 [字段说明](skills/ebook-to-chinese/references/preferences.md) 修改。告诉 AI 文件路径即可。可用 [另一份示例](skills/ebook-to-chinese/assets/alternative.json) 对比繁体中文、保留译文和节末注的效果。替换配置无需修改工作流。只有本次书稿适用的选择留在任务目录。

## 自检

Python 3.9 及以上，无第三方依赖。以下命令在仓库根目录执行，将大写文件名换成本地路径。

```sh
python3 -B skills/ebook-to-chinese/scripts/preferences.py
python3 -B skills/ebook-to-chinese/scripts/coverage.py SCOPE.json REVIEWS.json
python3 -B skills/ebook-to-chinese/scripts/epub_check.py BOOK.epub
python3 -B skills/ebook-to-chinese/scripts/epub_check.py NEW.epub --cover-only ORIGINAL.epub
python3 -B -m unittest discover -s tests -v
```

- [进度登记格式](skills/ebook-to-chinese/references/coverage.md) 适用于多批核查。登记齐全只证明清单有记录。
- [EPUB 检查](skills/ebook-to-chinese/references/epub.md) 只读本地文件。仅换原路径图片时才用 `--cover-only`。静态检查无法代替 EPUBCheck、语义复核或实机显示。
- 退出码 0 表示未发现所查硬错误，仍要阅读 `review`。1 表示存在问题或未完项，2 表示参数、配置或输入不支持。只对可信的本地文件使用脚本。
- 不支持运行脚本的宿主可按说明人工核对，并列明未执行项。请勿把未做的验证标成通过。

## 版权、隐私与反馈

本仓库的 [MIT 许可证](LICENSE) 适用于项目代码、工作流说明及自拟示例。它不授予用户所提供的原著、已出版译本、封面、插图或字体的使用权。对外分享译文或修订后的电子书前，请核实相应授权。外部工具与模型遵循各自的许可条款。

默认配置不带姓名、设备或历史书目。脚本不请求网络。Agent 所在环境怎样处理输入由宿主决定。书稿、读者偏好、设备信息和运行记录都应留在仓库外。反馈时请用自造的最小样例复现问题。

[贡献方法](CONTRIBUTING.md) · [行为验收](evals/README.md) · [版本记录](CHANGELOG.md)
