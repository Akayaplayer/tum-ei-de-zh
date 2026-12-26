# 德汉简体专业词典

面向德语授课的电气工程与信息技术课程的词典。覆盖电路、数字技术、半导体、计算机技术、编程和数学。非 TUM 官方项目。

[浏览和编辑词条](terms.tsv) · [贡献指南](CONTRIBUTING.md) · [AI 协作规范](AGENTS.md) · [下载 macOS 专业版](https://github.com/Ayakaplayer/tum-ei-de-zh/releases/latest)

<img width="373" height="263" alt="image" src="https://github.com/user-attachments/assets/693e27dd-ecfe-4a91-8f7e-1cac476fb56c" />




| 查询 | 原形 | 简体释义 |
| --- | --- | --- |
| Widerständen | Widerstand | 电阻 |
| Dotierungen | Dotierung | 掺杂 |
| Majoritätsladungsträger | Majoritätsladungsträger | 多数载流子 |
| Eigenwerten | Eigenwert | 特征值 |

公开仓库存放专业词条、词形、构建工具和本地扫描脚本。counts.tsv 只列出已收录词条在课程资料中的出现次数，每周更新。私人课程文件、其余扫描结果、第三方通用词库及本地合并版均不在仓库中。

## 在 Mac 上使用

仅支持 macOS 自带的「词典」，不支持 Windows、iPhone 和 iPad。其他系统可以直接在网页上搜索[词条表](terms.tsv)。

1. 从[发布页](https://github.com/Ayakaplayer/tum-ei-de-zh/releases/latest)下载 EI-Glossary.zip 并解压。
2. 打开「词典」，点「文件 → 打开词典文件夹」，把 EI-Glossary.dictionary 放进去。
3. 重新打开「词典」，在设置中勾选「德汉词典 · EI 专业术语」（v2026.12.26.3 及更早的版本叫「德汉简体 · EI 专业术语」），并拖到靠前的位置。
4. 在网页、PDF 等文字上用力点按单词，即可查词。德语中部分组合词可能未收录，可以尝试先分开选中再查询

词典不会自动更新。需要新词条时，重新下载发布页的最新版，替换旧文件。

有动手能力的话，也可以自己写脚本，定时拉取本仓库并重新构建词典。

## 使用前请了解
- 词条所列专业词汇在教材中的出现次数，可能因作者云盘课件的更新而调整
- 词条主要由 AI 整理和交叉审校，没有逐条经过人工核对，可能有错误或遗漏。考试和作业请以讲义、教材和老师的说法为准。
- 这是学生自发维护的项目，不定期更新。本项目与慕尼黑工业大学（TUM）没有隶属关系，也未经其认可。

## 报错和补词

发现错译、缺词或查不到的词形，请[提交 Issue](https://github.com/Ayakaplayer/tum-ei-de-zh/issues/new)，写明德语词、现有释义和建议的释义。也可以按[贡献指南](CONTRIBUTING.md)提交 PR，由维护者审核后合并。

请不要上传讲义、习题、试题的原文或截图，也不要填写姓名、学号等个人信息。Issue 和 PR 都是公开的。

## 从源码构建

使用 Python 3.9 或更新版本。前两条命令仅需 Python 标准库。最后一条需要 macOS 和本地 Apple Dictionary Development Kit，按实际位置指定 build_dict.sh。

```sh
python3 glossary.py
python3 -m unittest
python3 glossary.py --kit /path/to/DictionaryDevelopmentKit/bin/build_dict.sh
```

生成物位于 build/objects/EI-Glossary.dictionary。构建会重建 build/objects，请勿在该目录放置其他文件。

## 从本地资料筛选候选词

安装 Poppler 的 pdftotext 后，在仓库目录下运行以下命令，替换路径。资料按课程子目录存放，跳过 00 和 99 前缀的顶层目录及 99_ 归档目录。

```sh
python3 scan.py "/path/to/courses" "../private-scan"
```

首次扫描建立缓存，此后按文件大小和修改时间增量检查。changed.tsv 列出本次重读资料的候选词，candidates.tsv 列出全量候选。扫描重点是德语大写名词，无法直接处理纯图片内容。failed.json 记录未读或无可用文本的文件。结果可能含姓名和识别错误，仅供本地审核，请勿上传。扫描不会自动提交或发布。

## 贡献者

由 [Ayakaplayer](https://github.com/Ayakaplayer) 维护，词条由 Gemini、Claude 和 ChatGPT 协作整理和审校，分工见 [AI 协作规范](AGENTS.md)。

## 许可

词条采用 [CC BY-SA 4.0](LICENSE-TERMS.md)，脚本采用 [MIT](LICENSE)。
