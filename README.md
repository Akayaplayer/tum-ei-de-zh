# TUM EI 德汉简体专业词典

读德语讲义时，在单词上用力点按，中文释义就出现在光标旁，不必切换窗口，也不必猜它的原形。

这部词典为在德国读电气工程与信息技术（EI）的中文母语学生而做。通用词典往往只给出日常含义，这里优先给出课堂上的专业含义：Widerstand 首先是电阻，Sperrschicht 是耗尽层，Zweitor 是二端口网络。

[浏览和编辑词条](terms.tsv) · [贡献指南](CONTRIBUTING.md) · [AI 协作规范](AGENTS.md) · [下载 macOS 专业版](https://github.com/dingyuanda44-a11y/tum-ei-de-zh/releases/latest)

<img width="363" height="231" alt="image" src="https://github.com/user-attachments/assets/2a7e7f58-08aa-49f1-976c-61e889799867" />

## 有什么特点

- **按专业语境释义**：覆盖电路理论、数字技术、计算机技术、编程、半导体与微电子、电磁场、光电子学、信号处理、分析和线性代数，也收录讲义和试题中常见的学术德语。
- **变形也能查到**：复数、变格、动词变位和分词大多可以直接查到原形，不用自己还原。
- **标注词性和复数**：名词尽量附上 der、die、das 和复数，方便顺手记住。
- **离线、免费、开源**：装好后不需要联网，词条人人可以查看、纠错和补充。

截至 2026 年 12 月，共收录 6800 多条词条，可查词形 3.2 万多个，仍在持续更新。

| 讲义中遇到 | 原形 | 简体释义 |
| --- | --- | --- |
| Widerständen | Widerstand | 电阻 |
| Zweitoren | Zweitor | 二端口网络 |
| Sperrschichten | Sperrschicht | 阻挡层，耗尽层 |
| freigesetzt | freisetzen | 释放 |
| Eigenwerten | Eigenwert | 特征值 |

仓库只存放专业词条、词形和工具脚本，不含课程文件和第三方词库。

## 在 Mac 上使用

仅支持 macOS 自带的「词典」，不支持 Windows、iPhone 和 iPad。其他系统可以直接在网页上搜索[词条表](terms.tsv)。

1. 从[发布页](https://github.com/dingyuanda44-a11y/tum-ei-de-zh/releases/latest)下载 EI-Glossary.zip 并解压。
2. 打开「词典」，点「文件 → 打开词典文件夹」，把 EI-Glossary.dictionary 放进去。
3. 重新打开「词典」，在设置中勾选「德汉简体 · EI 专业术语」，并拖到靠前的位置。
4. 在网页、PDF 等文字上用力点按单词，即可查词。德语中部分组合词可能未收录，可以尝试先分开选中再查询。

词典不会自动更新。需要新词条时，重新下载发布页的最新版，替换旧文件。发布页可能比词条表晚几天。

### 进阶：自动更新

熟悉命令行的话，可以让 Mac 自己保持最新：用 launchd 定时拉取本仓库，词条有变化时按下文[从源码构建](#从源码构建)，确认构建成功后再替换词典文件夹中的旧版本。terms.tsv 和 glossary.py 要始终取自同一次提交。脚本有改动时，先核对再一起更新；还没核对或构建失败时，整套保留旧版本。

## 使用前请了解

- 词条主要由 AI 整理和交叉审校，没有逐条经过人工核对，可能有错误或遗漏。考试和作业请以讲义、教材和老师的说法为准。
- 这是学生自发维护的项目，不定期更新。本项目与慕尼黑工业大学（TUM）没有隶属关系，也未经其认可。

## 报错和补词

发现错译、缺词或查不到的词形，请[提交 Issue](https://github.com/dingyuanda44-a11y/tum-ei-de-zh/issues/new)，写明德语词、现有释义和建议的释义。也可以按[贡献指南](CONTRIBUTING.md)提交 PR，由维护者审核后合并。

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

## 许可

词条采用 [CC BY-SA 4.0](LICENSE-TERMS.md)，脚本采用 [MIT](LICENSE)。
