# git 分支分叉与 non-fast-forward push 复盘

> [!note] 🚨
> 一句话结论：**已 push 过的分支，绝不要用 `git reset --hard`**。本次 push 被拒（non-fast-forward）的根源，就是分支被 reset 到 master 上，导致本地与远程历史分叉。

## 一、现象

```bash
$ git push
 ! [rejected]  zhangyiqun_v2 -> zhangyiqun_v2 (non-fast-forward)
error: failed to push some refs
hint: Updates were rejected because the tip of your current branch is behind
hint: its remote counterpart. use 'git pull' before pushing again.
```

`git status -sb` 显示：

```
* zhangyiqun_v2...origin/zhangyiqun_v2 [ahead 32, behind 1]
```

- **ahead 32**：本地有 32 个提交远程没有 → 想 push 上去
- **behind 1**：远程有 1 个提交本地没有 → push 无法快进（fast-forward），被拒

## 二、根因

用 `git reflog` 一眼看出元凶是**中间那步 reset**：

```
HEAD@{4}: commit: 更新online feature          → 1f34cbdc
HEAD@{3}: reset: moving to HEAD               → (空操作)
HEAD@{2}: reset: moving to HEAD               → (空操作)
HEAD@{1}: reset: moving to origin/master      → 91695537   ← ★元凶
HEAD@{0}: commit: 更新工程机械online_feauture  → fa680b76
```

`git reset --hard origin/master` 把 `zhangyiqun_v2` 分支指针**直接指到 master 的提交上**，

丢掉了本分支独有提交（`1f34cbdc`）的引用 → 本地与远程历史分叉 → push 被拒。

> 注意：`reset --hard` 不只是「拉代码」，它**改写了分支指针**。要「把 master 的代码合进来」，正确动作是 `merge`，不是 `reset`。
> 

## 三、如何分析（诊断五步）

| 步骤 | 命令 | 看什么 |
| --- | --- | --- |
| 1 看分叉 | `git status -sb` | `ahead N, behind M` |
| 2 看两端 | `git log --oneline -3 HEAD` / `-3 origin/分支` | 两边 tip 各是什么 |
| 3 **看历史动作** | `git reflog` | 揪出 reset / merge / checkout 的痕迹（**最关键**） |
| 4 找共同祖先 | `git merge-base A B` | 分叉点 |
| 5 看各自独有 | `git log --oneline left..right` 和 `right..left` | 谁多了哪些提交 |
| 6 看内容 | `git diff` / 数特征数 | 判断谁是「超集」 |

**内容层面判断谁是超集**（本例关键一步）：本地 HEAD 1965 特征 ⊇ 远程 1963 特征，

说明本地已包含远程全部内容 → 冲突时保留本地一侧即无损。

## 四、如何解决

```bash
git fetch origin
git merge origin/master --no-edit      # 用 merge，绝不用 reset
# 若冲突 → 保留正确一侧 → git add → git commit
git push
```

**冲突三选一**：

- `git checkout --ours <file>`：保留本地（当前分支）版本
- `git checkout --theirs <file>`：保留被合并分支版本
- 手工合并：JSON 列表类（如特征字典）应做**并集**，不能单侧覆盖

本例中本地是超集，用 `--ours` 即可，且不丢任何特征。

## 五、reset vs merge（核心区别）

| 维度 | `git reset --hard` | `git merge` |
| --- | --- | --- |
| 作用 | **改写分支指针** | **把对方并进来** |
| 本分支独有提交 | 丢掉引用（危险） | 保留 |
| 适用场景 | 丢弃本地改动、整理未推送的本地历史 | 引入他人/别的分支的代码 |
| 已 push 的分支 | ❌ 禁止使用 | ✅ 正确姿势 |

## 六、如何避免

1. **已推送的分支永远不要 `git reset --hard`**；
2. 拉别的分支的代码用 `merge`，不是 `reset`；
3. 本仓库未配置 `pull.rebase`，`git pull` 会报 `divergent branches`，需显式 `--no-rebase`
    
    （或先 `git config pull.rebase false`）；
    
4. `git reflog` 是救命稻草——任何 `reset --hard` 之后都能靠它找回提交引用。

## 七、命令速查

```bash
# 诊断
git status -sb
git reflog
git log --oneline -5 HEAD
git merge-base HEAD origin/zhangyiqun_v2
git log --oneline HEAD..origin/zhangyiqun_v2   # 远程独有
git log --oneline origin/zhangyiqun_v2..HEAD   # 本地独有

# 解决（引入 master 最新）
git fetch origin
git merge origin/master --no-edit

# 冲突
git diff --name-only --diff-filter=U            # 列出冲突文件
git checkout --ours   <file>                     # 留本地
git add <file>
git commit --no-edit
git push

# 找回被 reset 丢掉的提交
git reflog
git reset --hard <丢掉前的提交hash>
```