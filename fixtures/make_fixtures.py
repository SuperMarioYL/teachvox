#!/usr/bin/env python3
"""Generate the synthetic fixtures used by the tests, the demo and the README.

Everything below is written for this repository — no network, no real student
data, no scraped templates. Text output is deterministic, so re-running the
script rewrites the same comments, the same CSV and the same docx content
(a .docx zip also stores file timestamps, so its bytes change run to run).

    python fixtures/make_fixtures.py
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))  # runnable without installing

from teachvox.students import RECORD_COLUMNS  # noqa: E402

#: Twelve comments as a teacher would keep them in a plain Markdown file.
COMMENTS_MD = (
    "你是一个爱笑的孩子，每次走进教室都会主动和老师打招呼。这个学期你在课堂上回答问题更勇敢了，"
    "虽然有时候说得不够完整，但是已经敢举手了。老师希望你继续保持这份勇敢。",
    "这个学期你在语文课上读课文的声音更响亮了，小组合作时也愿意把自己的想法说出来。"
    "如果你能把生字写得再工整一点，作业本会更好看。老师相信你一定能做到。",
    "你是一个热心肠的孩子，同学忘带文具时你总是第一个递过去。但是写作业时你的字迹有些潦草，"
    "常常需要擦掉重写。老师希望你继续加油，把字写清楚。",
    "老师发现你这学期对数学的兴趣明显变浓了，课间还会和同学讨论一道题的解法。"
    "同时，你的口算速度也快了不少，从五十道题要十分钟到现在的六分钟。希望你继续保持这样的钻研劲头。",
    "你是一个细心的孩子，每次值日都会把讲台收拾得整整齐齐。这个学期你在体育课上跑步的成绩进步了，"
    "虽然起跑时还是有慢半拍的小毛病，但是坚持跑完的样子让老师很感动。老师相信你会越来越棒。",
    "这个学期你交到了新朋友，课间总能看到你和同学一起跳绳。如果你能按时完成每天的听写作业，"
    "学习上会更踏实。老师希望你继续加油，不要怕犯错。",
    "你是一个安静的孩子，读书时特别专注，一节课能读完半本课外书。但是课堂上你很少主动举手，"
    "老师常常要等很久才听到你的声音。希望你在新的学期里勇敢一点，把自己的想法说出来。",
    "老师发现你画画时特别有耐心，一张手抄报能改三四遍。同时你在小组活动里愿意帮同学涂色、剪贴，"
    "是小组里的小帮手。如果你能把这份耐心也用到写字上，进步会更快。",
    "你是一个懂得关心别人的孩子，同桌生病那天你主动帮他记了作业。这个学期你的数学成绩有了小小的进步，"
    "虽然还有几道题会算错，但是订正得越来越认真。希望你继续努力，老师相信你。",
    "这个学期你在班级朗读比赛中拿了三等奖，站在台上的样子让老师很惊喜。但是课后的作业订正你有时会忘记，"
    "需要老师提醒两三次。希望你养成检查作业的习惯。",
    "你是一个活泼的孩子，运动会上你的跳绳成绩帮班里拿了好几分。同时老师也看到，你在课堂上坐不住，"
    "铅笔常常玩到掉在地上。如果你能把运动场上的专注带到课堂，你会更出色。",
    "老师发现你最近读了不少科普书，谈到恐龙时眼睛都在发光。希望你继续保持阅读的习惯，"
    "也把书里的故事讲给同学听。老师相信你会越来越自信。",
)

#: Six more comments stored the way a school form stores them: in a table.
COMMENTS_TABLE = (
    (
        "陈雨桐",
        "你是一个爱读书的孩子，午休时总能看到你捧着书。这个学期你的作文里多了自己的观察，"
        "虽然偶尔还会写错标点，但是老师能读出你的用心。希望你继续加油。",
    ),
    (
        "林一航",
        "你是一个有主见的孩子，讨论问题时常常能说出和别人不一样的想法。但是你和同学意见不同时容易着急，"
        "希望你学会先听完再回应。老师相信你能做到。",
    ),
    (
        "王梓萱",
        "这个学期你在英语课上敢开口了，单词发音比开学时清楚很多。如果每天能跟读十分钟，"
        "你的语感会更好。希望你继续坚持。",
    ),
    (
        "赵子睿",
        "你是一个手脚麻利的孩子，班级劳动时总是抢着搬东西。同时老师也提醒你，跑动时要注意安全，"
        "不要在走廊追打。希望你把这股劲头用在球场上。",
    ),
    (
        "孙可欣",
        "老师发现你写字的速度快了很多，作业能在放学铃响前交上来。但是字迹还需要更工整，"
        "尤其是横画。希望你放慢一点，把每一笔写到位。",
    ),
    (
        "周嘉禾",
        "你是一个会照顾人的孩子，同桌忘带雨伞时你把伞分了一半给他。这个学期你在数学上有了小小的进步，"
        "虽然计算还会粗心，但是肯一遍遍检查了。老师相信你。",
    ),
)

#: student_id, name, class, date, dimension, text
RECORD_ROWS = (
    ("s01", "陈雨桐", "三(2)班", "2026-09-18", "表现", "午休时主动整理班级图书角，把书按序号放回。"),
    ("s01", "陈雨桐", "三(2)班", "2026-10-09", "作业", "第一次在作文里写下自己的观察，用了三个比喻。"),
    ("s01", "陈雨桐", "三(2)班", "2026-11-20", "活动", "班级朗读比赛获二等奖，朗读时停顿自然。"),
    ("s02", "林一航", "三(2)班", "2026-09-25", "表现", "小组讨论中提出不同解法，但打断同学两次。"),
    ("s02", "林一航", "三(2)班", "2026-10-16", "表现", "开始等同学说完再回应，被小组记了一次进步。"),
    ("s02", "林一航", "三(2)班", "2026-11-27", "作业", "数学实践作业独立完成，步骤写得完整。"),
    ("s03", "王梓萱", "三(2)班", "2026-09-11", "表现", "英语课第一次主动举手朗读，声音偏小。"),
    ("s03", "王梓萱", "三(2)班", "2026-10-23", "作业", "单词听写连续三次全对。"),
    ("s03", "王梓萱", "三(2)班", "2026-12-04", "活动", "英语角活动中和同桌合作完成对话表演。"),
    ("s04", "赵子睿", "三(2)班", "2026-09-19", "表现", "大扫除时主动搬桌椅，一个人搬了六张。"),
    ("s04", "赵子睿", "三(2)班", "2026-10-30", "表现", "课间在走廊追跑，被提醒后立刻停下。"),
    ("s04", "赵子睿", "三(2)班", "2026-11-13", "活动", "运动会跳绳项目为班级拿到 9 分。"),
    ("s05", "孙可欣", "三(2)班", "2026-09-26", "作业", "课堂作业能在下课前交齐，字迹偏挤。"),
    ("s05", "孙可欣", "三(2)班", "2026-11-06", "作业", "田字格练字坚持四周，横画明显平稳。"),
    ("s05", "孙可欣", "三(2)班", "2026-12-02", "表现", "主动帮同桌讲解数学题的进位方法。"),
)


def write_comments_md(path: Path) -> None:
    header = (
        "# 三(2)班 期末评语（节选）\n\n"
        "<!-- 合成样例：由 fixtures/make_fixtures.py 生成，不含任何真实学生信息。 -->\n\n"
    )
    body = "\n\n".join(f"## 样本 {index}\n\n{text}" for index, text in enumerate(COMMENTS_MD, 1))
    path.write_text(header + body + "\n", encoding="utf-8")


def write_comments_docx(path: Path) -> None:
    """A 登记表: the comments live in table cells, only the title is a paragraph."""

    from docx import Document

    document = Document()
    document.add_heading("三(2)班 期末评语登记表", level=1)
    table = document.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    for cell, label in zip(table.rows[0].cells, ("姓名", "班级", "期末评语")):
        cell.text = label
    for name, comment in COMMENTS_TABLE:
        cells = table.add_row().cells
        cells[0].text = name
        cells[1].text = "三(2)班"
        cells[2].text = comment
    document.save(str(path))


def write_records_csv(path: Path) -> None:
    import csv

    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(RECORD_COLUMNS)
        writer.writerows(RECORD_ROWS)


def main() -> int:
    write_comments_md(HERE / "synthetic_comments.md")
    write_comments_docx(HERE / "synthetic_comments.docx")
    write_records_csv(HERE / "student_records.csv")
    print(f"已生成 {len(COMMENTS_MD)} 条 Markdown 评语、{len(COMMENTS_TABLE)} 条表格评语、"
          f"{len(RECORD_ROWS)} 行学生表现 -> {HERE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
