# TUM EI 德汉简体专业词典

面向德语授课的电气工程与信息技术课程。覆盖电路、数字技术、半导体、计算机技术、编程和数学。非 TUM 官方项目。

[浏览和编辑词条](terms.tsv) · [贡献指南](CONTRIBUTING.md) · [AI 协作规范](AGENTS.md) · [下载 macOS 专业版](https://github.com/dingyuanda44-a11y/tum-ei-de-zh/releases/latest)

<img width="363" height="231" alt="image" src="https://github.com/user-attachments/assets/2a7e7f58-08aa-49f1-976c-61e889799867" />


| 查询 | 原形 | 简体释义 |
| --- | --- | --- |
| Widerständen | Widerstand | 电阻 |
| Dotierungen | Dotierung | 掺杂 |
| Majoritätsladungsträger | Majoritätsladungsträger | 多数载流子 |
| Eigenwerten | Eigenwert | 特征值 |

公开仓库存放专业词条、词形、构建工具和本地扫描脚本。私人课程文件、扫描结果、第三方通用词库及本地合并版均不在仓库中。独立版可离线使用，不需要课程文件。

## 在 Mac 上使用

下载发布页的 EI-Glossary.zip，解压后将 EI-Glossary.dictionary 放入苹果「词典」的「文件 → 打开词典文件夹」中。重新打开词典，在设置中勾选「德汉简体 · EI 专业术语」，按需要拖到前面。已用合并版的用户无需重复安装。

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

词条优先给出专业语境下的含义。发现错译或缺词可直接提 PR。
