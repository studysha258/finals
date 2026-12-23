# 大三上期末知识清单

**[打开六门课的复习主页](https://studysha258.github.io/finals/)**

2026 秋季学期的个人复习笔记。点击课程名即可阅读、自测和标记已掌握的内容。

| 课程 | 复习内容举例 |
| --- | --- |
| [操作系统](https://studysha258.github.io/finals/os.html) | 虚拟内存、线程同步、文件系统、A4 速查 |
| [数据库系统](https://studysha258.github.io/finals/db.html) | 关系代数、SQL、数据库设计、模拟试卷 |
| [机器学习](https://studysha258.github.io/finals/ml.html) | 参数估计、模型优化、强化学习、课堂原图 |
| [嵌入式系统](https://studysha258.github.io/finals/embedded.html) | ARM、NEON 向量化、矩阵乘法 |
| [生物信息学](https://studysha258.github.io/finals/bio.html) | 功能注释、通路分析、多组学 |
| [马原](https://studysha258.github.io/finals/marx.html) | 哲学、政治经济学、科学社会主义、模拟练习 |

掌握记录只保存在当前浏览器。换设备、换浏览器或清除网站数据后，原记录不会自动同步。主页统计包含全部要点，单科页面按当前筛选范围显示进度。

课堂材料的页码供对照自有课件。模拟试题与题型预测仅供自测，考试范围与评分以任课教师通知为准。

[查看主页二维码](https://studysha258.github.io/finals/qr.png)

## 更新网页

网页由六份独立的 HTML 清单生成。默认从仓库的上一级文件夹读取“课程名期末知识清单.html”，也可以传入其他来源目录。使用 Python 3.9 或以上版本在仓库根目录运行以下命令。

~~~sh
python tools/build.py
git status --short
git diff --stat
~~~

生成器读取文件的修改日期，更新各课程入口、知识点数量和图片引用。主页模板和生成脚本位于 tools 目录。只改复习内容时，编辑原始清单后重新生成即可。

核对变动并在浏览器检查后，提交所需文件，推送到 main 分支。GitHub Pages 从该分支的 docs 目录发布，主页地址保持不变。
