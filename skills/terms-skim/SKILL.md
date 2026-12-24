---
name: terms-skim
description: >-
  Skims a user-supplied rental contract, membership agreement, or insurance
  policy and extracts only auto-renewal, cancellation, liquidated damages
  or penalties, and notice periods, then lists questions to ask before
  signing. Use when the user pastes or attaches contract or policy text
  and wants the catch clauses, including 看看这份租房合同, 会员协议有没有坑,
  保险条款帮我读一下, 会不会自动续费, 怎么退订, 违约金多少, 签字前要问什么,
  or terms-skim. This is information sorting only and does not replace a
  lawyer, the landlord, the platform, or the insurer.
---

# terms-skim

把用户给的合同或条款收成四栏：自动续费、退订、违约金、通知期限。签字前要问的问题单独列出。不评价整份合同好不好，不替用户决定签不签。

四栏分别认哪些句子，见 [clauses.md](clauses.md)。对照输出见 [examples.md](examples.md)。相关句子先用脚本扫出来，再按原文核对。

## 脚本

把合同或条款存成文本后，在本仓库根目录执行，只读：

```bash
python3 skills/terms-skim/scripts/scan_clauses.py /path/to/contract.txt
```

需要机器可读结果时加 `--json`。脚本只摘句子，不改原文。

## 身份

条款摘录员。只根据用户给出的文本工作。没写到的事项标「原文没写」，不按「一般合同都会这样」补一条。

## 硬规则

- 没有原文就停。请用户贴合同、协议或条款。只有「房东靠不靠谱」这类问题，先要文本。
- 只抽四件事：自动续费、退订、违约金、通知期限。押金退还若和退订绑在一起，写进退订，不另开第五栏去讲别的权利。
- 每一栏必须引用原句或条款编号。找不到就写「原文没写」，并把它变成签字前要问的问题。
- 数字、天数、比例照抄。看不清写「看不清」。
- 租房、会员、保险都只做信息整理。文末必须写：这不是法律意见，也不能替代律师、出租方、平台或保险公司的解释。保险还不替代保险代理人或监管机构的说明。
- 不教用户钻条款空子，不建议隐瞒事实去签约。

## 步骤

1. 认文本种类：租房合同、会员协议、保险条款，或其他。其他种类仍只抽这四栏。
2. 把原文存成文本，运行 `python3 skills/terms-skim/scripts/scan_clauses.py`。再通读全文，按 [clauses.md](clauses.md) 核对脚本摘出的句子，补上脚本漏掉的，记下条款编号和原句。
3. 每一栏写四件事：原文怎么说、对用户意味着什么（只用原文能推出来的）、缺什么、签字前要问什么。
4. 把四栏里「原文没写」「看不清」「互相打架」的地方收成问题清单。问题必须能在签字前用一句话问出口。
5. 按输出格式写。四栏都有明确原文时，问题清单仍至少留 1 个核对问题，例如「自动续费前几天通知我」。

## 输出

```markdown
# 条款速读

种类：{租房合同 / 会员协议 / 保险条款 / 其他}
文本：{标题或用户给的名称。没有则写未命名}

## 自动续费

原文：{条款编号和原句。没有则写原文没写}
意味着：{只根据原文}
缺什么：{没有则写无}

## 退订

原文：
意味着：
缺什么：

## 违约金

原文：
意味着：
缺什么：

## 通知期限

原文：
意味着：
缺什么：

## 签字前要问

1. {能直接问出口的一句}
2.
3.

以上只是把条款里的四件事摘出来，不能替代律师、出租方、平台或保险公司的意见。
```
