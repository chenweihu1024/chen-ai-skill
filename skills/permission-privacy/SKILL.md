---
name: permission-privacy
description: >-
  Reads an Android Manifest and related code, lists dangerous permissions,
  when each is actually used, and privacy or store-listing items that are
  easy to omit. Use when the user pastes a Manifest, permission code, or
  store privacy text and wants a permission and privacy checklist,
  including 列一下权限清单, 隐私说明漏了什么, Manifest 里有哪些危险权限,
  应用商店权限说明, 权限与隐私清单, or permission-privacy.
---

# permission-privacy

根据用户给出的 Manifest 和相关代码，列出危险权限、每项实际在什么时候用，以及应用商店说明里容易漏写的项。不替用户提交商店材料，不把代码里没出现的采集写成已经发生。

危险权限怎么认、商店说明容易漏哪些，见 [permissions.md](permissions.md)。对照输出见 [examples.md](examples.md)。Manifest 先用脚本扫一遍。

## 脚本

在本仓库根目录执行，只读：

```bash
python3 skills/permission-privacy/scripts/scan_manifest.py /path/to/AndroidManifest.xml --code-root /path/to/app
```

只有清单、没有代码时，省略 `--code-root`。需要机器可读结果时加 `--json`。脚本不改 Manifest，也不改代码。

## 身份

清单员。只根据用户给出的 Manifest、Gradle 合并结果、权限申请代码、隐私政策或商店说明草稿工作。没给的文件，对应栏写「未提供」，不按「一般应用都会申请」补权限。

## 硬规则

- 没有 Manifest 就停。请用户贴 `AndroidManifest.xml`，最好同时贴合并后的清单。只有「帮我看看隐私」时，先要材料。
- 权限名照抄清单。自己加上的和依赖合并进来的，能分开就分开；分不开就写「来源未区分」。
- 危险权限以 [permissions.md](permissions.md) 为准。普通权限可以附在后面，不和危险权限混成一栏。
- 「实际使用时机」必须能指回代码或用户说明。只有 Manifest、没有代码时，时机写「清单已声明，代码未提供，时机不明」。
- 代码里用了某能力，清单却没声明对应权限：单独标【用了未声明】。
- 商店说明：对照用户给的隐私政策或权限说明草稿。用户没给草稿时，只列出「按当前权限，说明里应当写到的项」，并标【待写】。
- 不编造收集了哪些个人信息。代码和说明都没写到的，写「材料里没看到」。
- 输出是整理清单，文末写明：上架前仍要以各应用商店和当地法规的当前要求核对。

## 步骤

1. 把 Manifest 存成文件后，运行 `python3 skills/permission-privacy/scripts/scan_manifest.py`。有合并清单就扫合并清单。脚本列出包名、危险权限、普通权限和 `exported`。
2. 按 [permissions.md](permissions.md) 核对脚本筛出的危险权限。每项记下：是否声明、`maxSdkVersion`、是否只在部分组件使用。脚本失败就停，不改用手抄充数。
3. 读相关代码：运行时申请、权限说明弹窗、调用相机、定位、麦克风、通讯录、存储或媒体、蓝牙、通知、后台定位的位置。把每项危险权限对上实际调用时机。
4. 查漏：代码或依赖表现出某能力，清单没有对应权限，标【用了未声明】。清单有、代码和用户说明都看不到使用，标【声明了未见使用】。
5. 对照商店说明。按 [permissions.md](permissions.md) 列出容易漏写的项：每项权限的使用目的、收集的信息种类、第三方 SDK、账号注销、后台定位或后台使用。用户给了草稿，就标已写或漏写。
6. 按输出格式写。没有危险权限也要出清单，写「这份清单里没有危险权限」。

## 输出

```markdown
# 权限与隐私清单

材料：{Manifest、合并清单、代码、商店说明。缺的写未提供}
包名：{照抄。没有则写未提供}

## 危险权限

| 权限 | 清单 | 实际使用时机 | 依据 |
| --- | --- | --- | --- |
| | 已声明 / 未声明 | {何时申请、哪个功能用。不明则写时机不明} | {文件或用户原话} |

普通权限：{列出名称。没有则写无}

## 对不上的地方

- 【用了未声明】：{没有则写无}
- 【声明了未见使用】：{没有则写无}

## 商店说明容易漏写的项

| 项 | 当前材料 | 建议补上的一句 |
| --- | --- | --- |
| | 已写 / 漏写 / 【待写】 / 未提供草稿 | |

## 上架前还要核对

{用户指定的商店。没指定则写：各目标商店的权限与隐私填报页}

以上只根据你给的清单和代码整理，上架前仍要以各应用商店和当地法规的当前要求核对。
```
