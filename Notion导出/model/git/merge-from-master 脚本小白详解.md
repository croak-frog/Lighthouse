# merge_from_master 脚本小白详解

> 配套阅读（技术版）：`merge_from_master_脚本解读.md`（本地文件）
> 
> 
> 这份文档假设你**刚接触 git**。所有术语第一次出现时都会用大白话解释，并尽量配一个生活化的类比和具体例子。
> 

---

## 目录

---

## 0. 先补一点 git 常识

看不懂后面的内容，大概率是这几个词没建立直觉。先用类比过一遍。

### 0.1 仓库、工作区、暂存区、提交

把 git 想成一个**游戏存档系统**：

| git 概念 | 类比 | 具体是什么 |
| --- | --- | --- |
| **仓库（repository）** | 整个游戏存档目录 | 一个包含 `.git` 文件夹的项目目录 |
| **工作区（working tree）** | 你此刻桌面上的文件 | 你能直接打开、编辑的那些文件 |
| **暂存区（index）** | “准备打包”的清单 | 你 `git add` 过、下次提交会包含的改动 |
| **提交（commit）** | 一次存档 | 给当前所有文件拍一张快照，并记录说明 |
| **提交编号（hash）** | 存档编号 | 一串像 `a1b2c3d` 的字符，用来精确指向某次存档 |

一次提交里包含：**当时所有文件的完整内容** + **作者、时间、说明** + **它的上一个提交是谁**（这叫“父提交”）。

所以 git 的历史不是“一串修改”，而是“一串快照”。每个快照都知道自己从哪个快照来。

### 0.2 分支到底是什么

**分支不是文件夹的副本，而是一个“会移动的书签”。**

假设历史是这样：

```
A ─ B ─ C
```

`master` 这个书签现在指着 `C`。你新建一个分支 `zhangyiqun_v2`，只是**多了一个书签**，仍然指着 `C`：

```
A ─ B ─ C
          ↑
      master, zhangyiqun_v2
```

之后你在 `zhangyiqun_v2` 上提交一次 `D`，只有 `zhangyiqun_v2` 这个书签往前走：

```
A ─ B ─ C ─ D
          ↑   ↑
       master  zhangyiqun_v2
```

**关键理解：**

- 建分支几乎不占空间，也不复制文件；
- “切分支”（checkout）是让工作区的文件变成那个书签指向的版本；
- 两个分支可以指向同一个提交，也可以各自往前跑。

### 0.3 远端和 `origin/master`

**远端（remote）** 就是“服务器上的那个仓库”。默认名字叫 `origin`，就像“默认联系人”。

- `origin/master`：**不是服务器本身**，而是你电脑上对“服务器 master 分支”的一张**快照书签**；
- 它不会自动更新。只有你执行 `git fetch` 或 `git pull` 时，它才会变成服务器上的最新位置；
- 你自己的本地分支 `master` 又是另一个书签，通常和 `origin/master` 指向同一个提交，但不一定。

画出来大概是这样：

```
服务器（真正的 origin）
   └── master → 提交 D

你的电脑
   ├── origin/master → 提交 D   （fetch 时同步过来的“远端快照”）
   └── master        → 提交 B   （你自己的本地分支，可能落后）
```

脚本要的是“服务器上的最新代码”，所以它看的是 **`origin/master`**，而不是本地 `master`。

### 0.4 `fetch` 和 `pull` 的区别

这两个命令初学者最容易混。

| 命令 | 做什么 | 会不会改你的文件 |
| --- | --- | --- |
| `git fetch` | 去服务器下载最新提交，更新 `origin/*` 这些“远端快照书签” | **不会**。你的工作区、本地分支都不动 |
| `git pull` | 先 `fetch`，再立刻 `merge` 到你当前分支 | **会**。可能改文件、可能产生冲突 |

类比：

- `fetch` = 去公告栏把最新通知抄回来，夹进自己的资料夹；
- `pull` = 抄回来之后，**立刻**把通知内容合并进你正在写的报告里。

脚本只用 `fetch`，因为它想先看清楚情况（目标分支在哪、落后多少），再自己决定怎么合并。如果直接 `pull`，就等于把“下载”和“合并”绑死，没法控制。

### 0.5 `merge`、快进、合并提交

`merge` 的意思是：**把另一条分支的提交，合并进你当前所在的分支。**

有两种结果。

#### 情况一：快进（fast-forward）

你的分支没有自己的新提交，只是落后于对方：

```
origin/master:  A ─ B ─ C ─ D
zhangyiqun_v2:  A ─ B
```

合并时，git 只需要把 `zhangyiqun_v2` 这个书签**直接挪到 D**：

```
origin/master:  A ─ B ─ C ─ D
zhangyiqun_v2:  A ─ B ─ C ─ D
```

没有产生任何新提交。这叫**快进**。可以理解为：“你只是在同一部电影里往后拖进度条”。

#### 情况二：合并提交（merge commit）

双方都有对方没有的提交：

```
origin/master:  A ─ B ─ C ─ D
zhangyiqun_v2:  A ─ B ─ E
```

git 不能简单挪书签，因为两边的历史已经分叉。它会创建一个**新的提交 M**，M 同时有**两个父提交**：E 和 D。

```
origin/master:  A ─ B ─ C ─ D
                      \       \
zhangyiqun_v2:         E ───── M
```

M 的意思是：“我把 E 和 D 两条历史合在一起了”。

- 第一父提交（`M^1`）= 你合并前所在的分支（这里是 E，即原来的 `zhangyiqun_v2`）；
- 第二父提交（`M^2`）= 被合并进来的分支（这里是 D，即 `origin/master`）。

这个“第一父/第二父”的知识，后面**找回被覆盖代码**时会用到。

#### 只允许快进：`--ff-only`

`git merge --ff-only` 的意思是：**能快进就快进，不能快进就放弃，绝不产生合并提交。**

脚本在“目标分支就是 master”时使用它，避免在 master 上制造合并提交、污染主分支历史。

### 0.6 冲突是什么

如果两边**改了同一个文件的同一处**，git 没法替你决定听谁的，就会停下来，把文件内容改成这样：

```
<<<<<<< HEAD
你所在分支的版本
=======
被合并分支（origin/master）的版本
>>>>>>> origin/master
```

这四行标记叫**冲突标记**。

- `<<<<<<< HEAD` 到 `=======` 之间：你当前分支（目标分支）的内容；
- `=======` 到 `>>>>>>>` 之间：要合进来的分支（master）的内容。

正常做法是人工编辑这个文件，删掉标记，留下想要的内容，然后 `git add` + `git commit`。

**本脚本默认不让你手工选**，而是直接规定：**冲突文件一律采用 master 的版本**。这对应你的需求“以 master 为主”。

### 0.7 stash（暂存抽屉）

假设你正在改代码，改到一半，突然要切分支。git 可能会说：

```
error: Your local changes would be overwritten by checkout
```

因为切分支会改文件，而你手上的改动还没提交，git 怕弄丢。

`git stash` 就是：**把桌上没写完的草稿先收进抽屉，桌面变干净；需要时再拿出来。**

```bash
git stash push -m "临时存一下"   # 收进抽屉
git stash list                   # 看看抽屉里有什么
git stash pop                    # 拿出来，并删除这条抽屉记录
```

`pop` 如果和当前文件冲突，**抽屉里的东西不会消失**，你可以解决冲突后再 `pop` 一次。

脚本的 `--stash` 选项就是自动做这件事：

```
检查脏 → stash → 切分支 → 合并 → stash pop
```

### 0.8 HEAD 和 detached HEAD

`HEAD` 可以理解为“**你现在站在哪里**”。

- 正常情况：HEAD 指向某个分支（比如 `zhangyiqun_v2`），分支再指向某个提交；
- **detached HEAD**：HEAD 不指向任何分支，而是直接指向某个提交。常见于 `git checkout <某个提交编号>` 或 `git checkout <tag>`。

detached 状态下你仍然可以看文件、改文件，但新提交不属于任何分支，容易丢。脚本对它的处理是：

- 如果目标是 `zhangyiqun_v2`：没关系，直接切过去；
- 如果目标是 `current`（沿用当前分支）：没有“当前分支”可用，跳过。

### 0.9 `MERGE_HEAD` 是什么

当一次 merge 因为冲突停下来、还没完成时，git 会在 `.git` 目录里放一个文件叫 `MERGE_HEAD`，里面写着“我正在合并哪个提交”。

它相当于 git 贴的一张便签：**“合并进行中，别走开。”**

- 有 `MERGE_HEAD`：说明 merge 已经开始，只是没结束（通常是冲突）；
- 没有 `MERGE_HEAD`：说明 merge **根本没开始**（比如被未跟踪文件挡住了）。

脚本靠它区分两种情况：前者叫 `conflict`（去解决冲突），后者叫 `error`（去处理失败原因）。这个区分很重要，否则你会被误导去找根本不存在的冲突。

### 0.10 一句话总结这个脚本

> **对每个仓库：先把服务器上的最新 master 下载到本地快照，再切到 `zhangyiqun_v2`，然后把 master 合并进来；遇到冲突就采用 master 的版本；全程只在本地操作，不推送。**
> 

---

## 1. 脚本到底想干什么

用两个具体场景建立整体印象。

### 场景一：你的分支只是落后（能快进）

```
origin/master:  A ─ B ─ C ─ D
zhangyiqun_v2:  A ─ B
```

脚本执行后：

```
origin/master:  A ─ B ─ C ─ D
zhangyiqun_v2:  A ─ B ─ C ─ D
```

结果状态：`ff`（快进），详情“快进 2 个提交”。

### 场景二：你自己也提交过（需要合并提交）

```
origin/master:  A ─ B ─ C ─ D
zhangyiqun_v2:  A ─ B ─ E
```

脚本执行后：

```
origin/master:  A ─ B ─ C ─ D
                      \       \
zhangyiqun_v2:         E ───── M
```

结果状态：`merged`，详情“合并 2 个提交”。

如果 E 和 C/D 改了同一个文件的同一处，就会冲突；脚本按 master 解决后，状态是 `merged-master`。

### 脚本不做什么

- **不 push**：所有合并只发生在你电脑上；
- **不碰未跟踪文件**：你没 `git add` 过的新文件，脚本不会删除或提交；
- **不在失败时硬来**：单个仓库失败只记录，不影响其他仓库；
- **不自动 rebase**：目标分支和 master 分叉时，如果是 master 自己，会跳过而不是改写历史。

---

## 2. 流程图逐节点详解

下面把你贴的流程图拆成“脚本在问什么 / 用什么命令 / 为什么 / 不同结果会怎样”。

### 2.1 第一步：解析命令行参数

你运行脚本时可以在后面加选项，例如：

```bash
./merge_from_master.sh --dry-run --stash feature_projects
```

脚本会一项一项读：

| 你写的内容 | 脚本怎么理解 |
| --- | --- |
| `--dry-run` | 只预览，不真正合并 |
| `--stash` | 工作区脏时自动暂存，结束后恢复 |
| `feature_projects` | 只处理这个仓库，不扫描全部 |
| `--source main` | 源分支用 main，而不是 master |
| `--target current` | 合并到各仓库当前所在的分支 |
| `--keep-conflict` | 冲突时停下来，保留现场，不自动解决 |
| `--exclude xxx` | 额外排除某个仓库 |
| `--no-exclude` | 不排除任何仓库（连文档目录也处理） |

**为什么要先解析参数：** 后面的所有行为都依赖这些开关。比如 `DRY_RUN=1` 会让脚本在真正动手前停下来。

**小白提示：** 选项和仓库名的顺序无所谓，但带值的选项（如 `--source main`）后面必须跟值，否则脚本会立刻报错退出。

---

### 2.2 第二步：扫描工作区，找出所有仓库

脚本会看 `/Users/jess/Downloads/git` 下面的**一级子目录**：

```bash
for d in "$WORKSPACE_DIR"/*/; do
  [ -d "$d/.git" ] || continue
  ...
done
```

逐句翻译：

- `"$WORKSPACE_DIR"/*/`：列出工作区下的所有一级文件夹；
- `[ -d "$d/.git" ]`：这个文件夹里有 `.git` 目录吗？
- 有 → 它是一个独立仓库，加入待处理列表；
- 没有 → 不是仓库，跳过。

**为什么只扫一级：** 这个工作区的约定是“一个一级目录 = 一个仓库”。如果递归扫描，会把仓库里的 `.venv`、`node_modules`、甚至嵌套的 git 仓库也扫出来，造成误操作。

**默认排除三个目录：**

```
exercise
compare_v1
algorithm_answer_framework
```

原因：它们要么不是 git 仓库，要么是练习/文档/对比分析，没有“从 master 同步”的需求。

**例外：** 如果你在命令行**明确点名**某个被排除的仓库，脚本仍然会处理它，只打印一句提示。因为“用户明确要求”优先于默认规则。

**如果扫描结果为空：** 脚本报错并以退出码 2 结束，提示“没有找到任何 git 仓库”。

---

### 2.3 第三步：对每个仓库执行 `process_repo`

这是脚本的主体。下面按你流程图里的 ①～⑨ 逐个拆。

---

#### ① 有 `origin` 远端吗？

脚本执行：

```bash
git -C "$repo" remote get-url origin
```

**这句话在问：** 这个仓库有没有配置一个叫 `origin` 的远端地址？

- 有 → 继续；
- 没有 → 记录 `skipped`，原因“无 origin 远端”。

**为什么要有远端：** 脚本的核心动作是“从服务器拉最新 master”。没有远端，就没有“最新”可言。工作区里可能存在纯本地的临时仓库，跳过它们是合理的。

`git -C "$repo"` 的意思是“在 `$repo` 这个目录里执行 git 命令”，等价于先 `cd` 过去再执行，但不会真的改变脚本的当前目录。

---

#### ② 记录当前分支；有进行中的操作吗？

**先记录当前分支：**

```bash
orig_branch="$(git -C "$repo" symbolic-ref --short -q HEAD)"
```

- 正常在分支上：返回分支名，例如 `master`；
- detached HEAD：返回空字符串。

脚本记录它，一是为了汇总表显示，二是为了判断“是否需要切换分支”。

**再检查有没有“进行中的 git 操作”：**

```bash
for state in MERGE_HEAD CHERRY_PICK_HEAD REVERT_HEAD rebase-merge rebase-apply; do
  [ -e "$git_dir/$state" ] && return 0
done
```

这些文件/目录存在，说明仓库正处在某种“做了一半”的状态：

| 状态文件 | 含义 |
| --- | --- |
| `MERGE_HEAD` | 正在合并，冲突还没解决 |
| `CHERRY_PICK_HEAD` | 正在摘取某个提交，冲突未解决 |
| `REVERT_HEAD` | 正在撤销某个提交，冲突未解决 |
| `rebase-merge` / `rebase-apply` | 正在变基（rebase） |

**为什么直接跳过：** 在这些状态下再发起一次 merge，会把现场搅得更乱，甚至让你已经解决的冲突白费。正确做法是先把当前操作做完或中止，再运行脚本。

**detached HEAD 的特殊处理：**

- 目标分支是 `zhangyiqun_v2`（默认）→ 可以继续，等会儿 checkout 过去就行；
- 目标分支是 `current` → 没有当前分支可用，只能跳过。

---

#### ③ `git fetch --prune origin`

```bash
GIT_TERMINAL_PROMPT=0 git -C "$repo" fetch --prune origin
```

**这句话在做什么：** 去服务器下载所有最新提交，更新本地的 `origin/*` 快照书签。

拆开看：

| 部分 | 作用 |
| --- | --- |
| `fetch` | 下载，但**不改你的工作区和本地分支** |
| `--prune` | 服务器上已删除的远端分支，本地对应的 `origin/xxx` 也一起删掉，避免陈旧引用 |
| `GIT_TERMINAL_PROMPT=0` | 如果需要输入账号密码，**立即失败**，而不是卡在那里等你输入 |
| `origin` | 只从 `origin` 这个远端拉 |

**为什么用 fetch 不用 pull：** 见 0.4。脚本要自己控制“什么时候合并、合并到哪个分支”。

**dry-run 也会 fetch：** 因为“落后几个提交”必须基于最新的 `origin/master` 计算。如果不联网，预览结果可能是过时的。帮助里也写了这一点。

**如果 fetch 失败：**

- 网络不通、没有权限、仓库地址错误等；
- 记录 `error`，详情取 git 输出的最后一行；
- **继续处理下一个仓库**，不会整体中断。

---

#### ④ 解析源分支（master → main）

```bash
git show-ref --verify --quiet refs/remotes/origin/master
```

**这句话在问：** 本地有没有 `origin/master` 这个远端快照？

- 有 → 源分支就是 `master`；
- 没有，且用户没有显式指定 `--source` → 再找 `origin/main`；
- 两个都没有 → 记录 `error`，跳过这个仓库。

**为什么要检查 `origin/master` 而不是本地 `master`：**

- 本地 `master` 可能根本不存在（你只 checkout 了工作分支）；
- 即使存在，也可能落后于服务器。

**为什么要回退到 `main`：** 这个工作区里 `model_dev_utils` 等仓库的主分支叫 `main`，不叫 `master`。

**为什么显式指定 `--source` 后不回退：** 你明确说了用某个分支，脚本就不该擅自换成别的。如果那个分支不存在，直接报错，让你知道。

最终脚本会得到一个“引用名”，例如：

```
origin/master
```

后面的 `git merge`、`git cat-file`、`git checkout` 都用这个引用。

---

#### ⑤ 解析目标分支（本地 / 远端 / 都没有）

目标分支默认是 `zhangyiqun_v2`，可以用 `--target` 改。

脚本分别检查两件事：

```bash
git show-ref --verify --quiet refs/heads/zhangyiqun_v2          # 本地有没有
git show-ref --verify --quiet refs/remotes/origin/zhangyiqun_v2 # 远端快照有没有
```

于是有三种情况：

| 本地有？ | 远端有？ | 脚本怎么做 | 执行后你在哪 |
| --- | --- | --- | --- |
| ✅ | 任意 | `git checkout zhangyiqun_v2` | 切到本地已有的分支 |
| ❌ | ✅ | `git checkout -b zhangyiqun_v2 --track origin/zhangyiqun_v2` | 新建本地分支，并让它跟踪远端同名分支 |
| ❌ | ❌ | `git checkout -b zhangyiqun_v2 origin/master` | 基于 master 最新提交新建分支 |

**第三种情况对应你的需求：** “如果没有 `zhangyiqun_v2` 就新增一个这样的分支。”

**为什么检查放在 fetch 之后：** 远端到底有没有这个分支，必须看 fetch 之后的最新快照。否则可能误判为“没有”，然后重复创建。

**`target_new` 这个标记：** 脚本用 `target_new=1` 记住“这个分支是这次新建的”。后面汇总时，才能把结果标成 `created`（新建）而不是 `up-to-date`（已是最新）。

---

#### ⑥ 工作区脏吗？

```bash
git status --porcelain --untracked-files=no
```

**“脏”（dirty）的意思是：有已跟踪文件被修改、删除或暂存了，但还没提交。**

举例，输出可能是：

```
 M poetry_config/README.md
```

- 第一列空格 + `M`：文件被修改，还没暂存；
- `M` （M 在前）：已暂存，还没提交；
- `D`：被删除；
- `??`：未跟踪的新文件。

**关键：`--untracked-files=no` 让 `??` 不出现。** 也就是说：

> **未跟踪的新文件不算“脏”。**
> 

为什么这样设计：

- 未跟踪文件通常是不该提交的生成物（日志、缓存、Excel 导出）；
- 如果因为它们就跳过整个仓库，脚本会变得很难用；
- 但它们仍可能在切分支/合并时被 git 拒绝覆盖，那种情况会在后面以 `error` 报出来，不会被静默忽略。

**如果脏，且没有加 `--stash`：**

- 记录 `skipped`，原因“工作区不干净”；
- **完全不动你的文件**，这是最安全的默认行为。

**如果脏，且加了 `--stash`：**

```bash
git stash push -m "merge_from_master auto-stash 2026-10-21 10:30:00"
```

- 把已跟踪的改动收进抽屉；
- 工作区变干净；
- 记下 `stash_done=1`，结束后要负责恢复。

**dry-run 时不会真的 stash：** 预览不应该改变任何状态。脚本会打印“将自动 stash”，然后按“假设已经 stash”继续推算结果。

---

#### ⑦ 切到目标分支

这一步分三种情况，和 ⑤ 的三种情况对应。

**情况 A：目标分支是这次新建的（两边都没有）**

```bash
git checkout -b zhangyiqun_v2 origin/master
```

- 从 `origin/master` 当前指向的提交创建一个新分支；
- 并立刻切过去；
- 此时工作区文件变成 master 最新版本；
- 因为分支起点就是 master 最新提交，所以后面算出来 `ahead = 0`。

**情况 B：本地已有目标分支，但当前不在上面**

```bash
git checkout zhangyiqun_v2
```

- 切过去；
- 工作区文件变成该分支的版本；
- 如果工作区有未提交改动、且会被覆盖，git 会拒绝（但脚本已经在第 ⑥ 步处理过脏工作区）。

**情况 C：本地没有、远端有**

```bash
git checkout -b zhangyiqun_v2 --track origin/zhangyiqun_v2
```

- 在本地创建同名分支；
- 起点是远端的那个提交；
- `--track` 让它“记住”远端的同名分支，以后 `git push` / `git pull` 有默认目标。

**`work_ref` 是什么：**

真实执行时，切完分支后“目标分支”就是 `HEAD`（你当前所在位置）。

但 dry-run 不切分支，所以脚本用一个“替身”来计算：

- 本地有目标分支 → `refs/heads/zhangyiqun_v2`
- 只有远端有 → `refs/remotes/origin/zhangyiqun_v2`
- 两边都没有 → `origin/master`

这样预览时算的也是“目标分支会发生什么”，而不是“你当前分支会发生什么”。

**切换失败会怎样：**

- 比如目标分支已经在另一个 worktree（另一个工作目录）里被检出；
- 或者未跟踪文件会被覆盖；
- 记录 `error`，并**恢复之前 stash 的改动**（通过统一收尾函数）。

---

#### ⑧ 计算 `ahead` 和 `behind`

```bash
ahead="$(git rev-list --count "$work_ref..$source_ref")"
behind="$(git rev-list --count "$source_ref..$work_ref")"
```

先理解 `A..B` 这个写法：

> **`A..B` = “B 有、但 A 没有”的提交。**
> 

所以：

| 变量 | 公式 | 白话 |
| --- | --- | --- |
| `ahead` | `目标分支..origin/master` | master 有、目标分支没有 → **这次能合进来几个提交** |
| `behind` | `origin/master..目标分支` | 目标分支有、master 没有 → **目标分支自己领先几个提交** |

举例：

```
origin/master:  A ─ B ─ C ─ D
zhangyiqun_v2:  A ─ B ─ E
```

- `ahead = 2`（C、D）
- `behind = 1`（E）

**判断规则：**

| 条件 | 说明 | 脚本动作 |
| --- | --- | --- |
| `behind == 0` | 目标分支没有自己的新提交 | 可以快进 |
| `behind > 0` | 目标分支有自己的提交，历史分叉 | 只能产生 merge commit |

---

#### ⑨ 执行合并前的几种分支判断

这一段是流程图中“目标 == 源？”和“ahead == 0？”的部分。

#### 情况一：目标分支就是源分支

只会在你设置 `--target master`，或者 `--target current` 且当前就在 master 时出现。

这时脚本**不允许制造 merge commit**，只做三选一：

1. `ahead == 0` → `up-to-date`（已经包含 master 全部提交）；
2. `behind == 0` → `git merge --ff-only`（快进）；
3. 两边都有对方没有的提交（分叉）→ `skipped`，提示“需手工 rebase”。

**为什么：** 在共享的 master 上自动生成 merge commit 会污染主分支历史。分叉时正确做法是人工决定 rebase 还是 reset，不该由批处理脚本擅自处理。

#### 情况二：没有新提交可合（`ahead == 0`）

- 如果目标分支是本次新建的 → `created`；
- 否则 → `up-to-date`。

为什么新建分支也是 `ahead == 0`：因为它就是从 `origin/master` 的最新提交拉出来的，两者指向同一个位置。

#### 情况三：dry-run

脚本只打印：

```
(dry-run) 将快进 3 个提交：zhangyiqun_v2 <- origin/master
```

或：

```
(dry-run) 将合并 2 个提交（会产生 merge commit）
```

然后返回，**不执行任何 merge**。

#### 情况四：正常合并

```bash
git merge --no-edit -m "Merge origin/master into zhangyiqun_v2" origin/master
```

- `--no-edit`：不要打开编辑器让我写提交信息；
- `-m "..."`：直接用这句话作为合并提交的说明；
- 如果能快进，git 会快进，`-m` 被忽略；
- 如果不能快进，git 创建 merge commit。

合并成功后，脚本根据**合并前**算出的 `can_ff` 标记结果：

- `can_ff == 1` → `ff`；
- 否则 → `merged`。

---

#### ⑩ 如果合并失败：先分清是“冲突”还是“根本没开始”

```bash
git rev-parse -q --verify MERGE_HEAD
```

**有 `MERGE_HEAD`：** merge 已经开始了，只是卡在冲突上 → 进入冲突处理。

**没有 `MERGE_HEAD`：** merge 根本没开始 → 记录 `error`。

最典型的“没开始”情况：

```
error: Untracked working tree files would be overwritten by merge:
        new.txt
Please move or remove them before you merge.
```

解释：

- 你的仓库里有一个**未跟踪**文件 `new.txt`；
- master 里新增了一个同名文件；
- git 怕覆盖你未跟踪的文件，所以拒绝开始合并；
- 此时没有任何冲突标记，也没有 `MERGE_HEAD`。

**这不是冲突，是合并被挡住了。** 处理方法是把 `new.txt` 移走、删除或提交，然后重跑。

---

#### ⑪ 冲突处理：默认 master 胜出

#### 先列出冲突文件

```bash
git diff --name-only --diff-filter=U
```

- `--diff-filter=U` 只列 **U = Unmerged（未合并）** 的文件；
- 这些就是带 `<<<<<<<` 标记的文件。

#### 如果加了 `--keep-conflict`

脚本**什么都不改**：

- 保留冲突标记；
- 保留 `MERGE_HEAD`；
- 记录 `conflict`；
- 如果你之前 stash 过，**故意不恢复**，并提示“改动仍在 stash 中”。

为什么故意不恢复：在一个没完成的 merge 上 `stash pop`，只会让冲突叠冲突。正确顺序是：先解决 merge、提交，再 `git stash pop`。

#### 默认策略：逐个文件取 master

对每个冲突文件 `path`，脚本先问：

```bash
git cat-file -e "origin/master:$path"
```

**这句话在问：这个文件在 master 的最新提交里存在吗？**

- **存在** → 用 master 的完整版本覆盖：
    
    ```bash
    git checkout origin/master -- "$path"
    ```
    
- **不存在（master 删除了它）** → 本地也删除：
    
    ```bash
    git rm -f -- "$path"
    ```
    

这覆盖了三种常见冲突：

| 冲突类型 | master 侧 | 脚本动作 |
| --- | --- | --- |
| 两边都改了同一文件 | 有 | 取 master 版本 |
| 两边都新增了同名文件 | 有 | 取 master 版本 |
| 一边改、一边删 | master 删除 | 本地也删除 |
| 一边改、一边删 | master 修改 | 取 master 版本 |

#### 只暂存已跟踪文件

```bash
git add -u
```

- `-u` = 只处理**已跟踪**文件的修改和删除；
- 不用 `git add -A`，避免把工作区里的日志、缓存、导出文件也带进 merge commit。

#### 提交合并

```bash
git commit --no-edit
```

- 使用 merge 过程准备好的提交信息；
- 不打开编辑器；
- 成功 → `merged-master`，详情会写“取 master 几个、删除几个”。

#### 自动解决失败怎么办

如果：

- 某个文件取版本/删除失败，或
- 还有未合并文件，或
- 提交被钩子拒绝，

脚本会：

- 保留 merge 现场（`MERGE_HEAD` 还在）；
- 记录 `conflict`；
- 不恢复 stash；
- 提示你手工处理。

---

#### ⑫ 收尾：恢复 stash

所有正常路径最后都会调用 `finish_repo`：

1. 如果本次 stash 过，执行 `git stash pop`；
2. 打印成功/警告/错误；
3. 写入汇总结果。

**如果 `stash pop` 冲突：**

- 你的合并结果**已经提交成功**；
- 但拿回改动时和合并后的文件冲突；
- 状态升级为 `stash-conflict`（计入失败）；
- stash 条目**不会丢失**，解决冲突后可再次 `pop`。

为什么状态要升级：如果报 `ok`，你会以为一切正常，但实际上工作区还有冲突。宁可报“失败”，让你去看一眼。

---

### 2.4 最后：打印汇总表

所有仓库处理完后，脚本输出：

```
================ 汇总 ================
REPO                        BRANCH             RESULT       DETAIL
------------------------------------------------------------...
feature_projects            zhangyiqun_v2      ff           快进 6 个提交
model_dev_utils             zhangyiqun_v2      created      新建 zhangyiqun_v2（基于 origin/main）
...
共 11 个仓库：成功 11，跳过 0，失败/冲突 0
```

**退出码：**

| 退出码 | 含义 |
| --- | --- |
| `0` | 没有失败/冲突（可能有跳过） |
| `1` | 至少一个仓库失败或冲突 |
| `2` | 参数错误、找不到仓库等环境问题 |

退出码的作用：如果你以后把脚本放进定时任务或其他自动化流程，可以通过它判断这次是否“全部成功”。

---

## 3. 六个仓库的完整故事

下面用六个虚构仓库，把常见情况从头到尾走一遍。假设远端都叫 `origin`。

### 3.1 仓库 A：落后但没分叉 → `ff`

**执行前：**

```
origin/master:  A ─ B ─ C ─ D
zhangyiqun_v2:  A ─ B
```

**脚本步骤：**

1. fetch → `origin/master` 指向 D；
2. 目标分支本地有；
3. 工作区干净；
4. checkout `zhangyiqun_v2`；
5. `ahead = 2`（C、D），`behind = 0`；
6. 可以快进；
7. `git merge origin/master`；
8. 书签直接挪到 D。

**执行后：**

```
origin/master:  A ─ B ─ C ─ D
zhangyiqun_v2:  A ─ B ─ C ─ D
```

**汇总：** `ff`，快进 2 个提交。

---

### 3.2 仓库 B：双方都有新提交 → `merged`

**执行前：**

```
origin/master:  A ─ B ─ C ─ D
zhangyiqun_v2:  A ─ B ─ E
```

**脚本步骤：**

1. `ahead = 2`（C、D），`behind = 1`（E）；
2. 不能快进；
3. 执行 merge；
4. 没有冲突 → 创建 merge commit M。

**执行后：**

```
origin/master:  A ─ B ─ C ─ D
                      \       \
zhangyiqun_v2:         E ───── M
```

**汇总：** `merged`，合并 2 个提交。

**此时：**

- `M^1` = E（你原来的 v2）；
- `M^2` = D（origin/master）。

---

### 3.3 仓库 C：没有目标分支 → `created`

**执行前：**

```
origin/master:  A ─ B ─ C ─ D
本地分支:       只有 master（可能还停在 B）
```

本地和远端都没有 `zhangyiqun_v2`。

**脚本步骤：**

1. fetch；
2. 检查目标分支：本地没有、远端没有 → `target_new = 1`；
3. 工作区干净；
4. `git checkout -b zhangyiqun_v2 origin/master`；
5. 新分支指向 D；
6. `ahead = 0`；
7. 因为 `target_new = 1`，结果记为 `created`，而不是 `up-to-date`。

**执行后：**

```
origin/master:  A ─ B ─ C ─ D
zhangyiqun_v2:  A ─ B ─ C ─ D
```

**汇总：** `created`，新建 `zhangyiqun_v2`（基于 `origin/master`）。

**注意：** 这个新分支默认会跟踪 `origin/master`（git 的默认行为）。详见 FAQ 第 7 条。

---

### 3.4 仓库 D：冲突 → `merged-master`

**执行前：**

```
origin/master:  A ─ B ─ C ─ D
zhangyiqun_v2:  A ─ B ─ E
```

两边都改了 `config.py` 的同一行。

**脚本步骤：**

1. merge 开始，git 停下来；
2. 文件变成：
    
    ```python
    <<<<<<< HEAD
    timeout = 30          # v2 的版本
    =======
    timeout = 60          # master 的版本
    >>>>>>> origin/master
    ```
    
3. 脚本发现 `MERGE_HEAD` 存在，列出冲突文件 `config.py`；
4. 检查 `origin/master:config.py` 存在；
5. `git checkout origin/master -- config.py`，整个文件换成 master 版本；
6. `git add -u`；
7. `git commit --no-edit`，创建 M；
8. 状态 `merged-master`。

**执行后：**

```
origin/master:  A ─ B ─ C ─ D
                      \       \
zhangyiqun_v2:         E ───── M
```

M 里的 `config.py` 是 master 版本（`timeout = 60`）。

**你的版本去哪了？** 仍保存在 `M^1`（也就是 E）里，可以这样找回：

```bash
git show HEAD^1:config.py
```

详见 FAQ 第 5 条。

---

### 3.5 仓库 E：工作区脏 → `skipped` 或 `--stash`

**执行前：**

```
$ git status --short
 M poetry_config/README.md
```

已跟踪文件被修改，未提交。

**默认运行：**

- 脚本记录 `skipped`，原因“工作区不干净”；
- 你的修改原封不动；
- 这个仓库不会合并。

**加 `--stash` 运行：**

1. `git stash push` → 工作区干净，改动进抽屉；
2. 切分支；
3. 合并；
4. `git stash pop` → 改动回到工作区。

如果 pop 顺利：结果正常（`ff` / `merged` / `created`）。

如果 pop 冲突：结果 `stash-conflict`，stash 条目保留，需要手工处理。

---

### 3.6 仓库 F：未跟踪文件挡住合并 → `error`

**执行前：**

- 工作区有一个未跟踪文件 `new.txt`（`?? new.txt`）；
- master 里也新增了 `new.txt`。

**脚本步骤：**

1. 未跟踪文件不算“脏”，所以脚本不会跳过；
2. 切分支、计算 ahead/behind 都正常；
3. `git merge` 拒绝开始：
    
    ```
    error: Untracked working tree files would be overwritten by merge:
            new.txt
    ```
    
4. 没有产生 `MERGE_HEAD`；
5. 脚本记录 `error`，详情“合并失败：...”。

**怎么处理：**

```bash
# 三选一
mv new.txt new.txt.bak      # 移走
rm new.txt                  # 删除
git add new.txt && git commit -m "add new.txt"   # 提交
```

然后重新运行脚本。

---

## 4. 命令白话词典

脚本里出现的 git 命令，按“它到底在干嘛”列一遍。

| 命令 | 白话解释 | 会改你的文件吗 |
| --- | --- | --- |
| `git -C <dir> ...` | 在指定目录里执行 git 命令，等价于先 cd 过去 | — |
| `git remote get-url origin` | 查 origin 的地址 | 否 |
| `git symbolic-ref --short -q HEAD` | 当前在哪个分支；detached 时为空 | 否 |
| `git rev-parse --git-dir` | `.git` 目录在哪 | 否 |
| `git fetch --prune origin` | 下载远端最新，更新 `origin/*` 快照，清理已删除的远端分支 | 否 |
| `git show-ref --verify --quiet <ref>` | 某个引用（分支/远端快照）存不存在 | 否 |
| `git status --porcelain --untracked-files=no` | 机器可读的状态；只列已跟踪文件的改动 | 否 |
| `git stash push -m "..."` | 把未提交改动收进抽屉 | 是（工作区变干净） |
| `git stash pop` | 把抽屉里的改动拿出来；冲突时抽屉保留 | 是 |
| `git stash list` | 看抽屉里有哪些记录 | 否 |
| `git checkout <分支>` | 切到某个分支，工作区变成那个分支的版本 | 是 |
| `git checkout -b <新分支> <起点>` | 创建并切换到新分支 | 是 |
| `git checkout -b <新分支> --track origin/<同名>` | 创建本地分支并跟踪远端同名分支 | 是 |
| `git rev-list --count A..B` | 数“B 有、A 没有”的提交个数 | 否 |
| `git rev-parse <ref>` | 把引用换算成提交编号 | 否 |
| `git merge origin/master` | 把 origin/master 合并进当前分支 | 是 |
| `git merge --ff-only origin/master` | 只允许快进，否则失败 | 是（仅快进时） |
| `git merge --no-edit -m "..." <ref>` | 合并，并用指定文字作为合并提交说明 | 是 |
| `git rev-parse -q --verify MERGE_HEAD` | 是否正在合并中 | 否 |
| `git diff --name-only --diff-filter=U` | 列出未合并（冲突）的文件 | 否 |
| `git cat-file -e origin/master:<path>` | 这个文件在 master 里存不存在 | 否 |
| `git checkout origin/master -- <path>` | 用 master 的版本覆盖这个文件，并暂存 | 是 |
| `git rm -f -- <path>` | 删除文件并暂存删除 | 是 |
| `git add -u` | 暂存所有已跟踪文件的修改/删除 | 只改暂存区 |
| `git commit --no-edit` | 用现成的说明提交 | 是（产生提交） |
| `git log --oneline --graph --decorate -10` | 图形化看最近 10 条历史 | 否 |
| `git reflog` | 看 HEAD 的移动记录，找回误操作的好工具 | 否 |

---

## 5. 结果状态怎么读，下一步做什么

| 状态 | 白话 | 你需要做什么 |
| --- | --- | --- |
| `up-to-date` | 目标分支已经包含 master 全部提交 | 不用管 |
| `ff` | 快进成功，书签直接前移 | 不用管 |
| `merged` | 产生了合并提交 | 可以 `git log --graph` 看一眼 |
| `merged-master` | 有冲突，已按 master 解决并提交 | **建议检查**冲突文件是否符合预期；如需找回自己的版本，见 FAQ 5 |
| `created` | 目标分支原本不存在，已新建 | 如需共享，执行 `git push -u origin zhangyiqun_v2` |
| `dry-run` | 只是预览 | 看详情，决定是否正式执行 |
| `skipped` | 因脏工作区、detached、进行中操作、master 分叉等跳过 | 看 DETAIL 原因，处理后再跑 |
| `error` | fetch、切分支、新建分支或合并失败 | 看 DETAIL 最后一行错误 |
| `conflict` | 冲突未解决（`--keep-conflict` 或自动解决失败） | 进仓库手工解决 |
| `stash-conflict` | 合并成功，但恢复 stash 时冲突 | 进仓库解决 stash 冲突 |

**退出码：** 0 = 无失败；1 = 有失败/冲突；2 = 参数或环境错误。

---

## 6. 常见问题 FAQ

### 1. 脚本会自动 push 吗？

**不会。** 它只做本地 fetch、checkout、merge、commit。

要推送新分支：

```bash
cd <仓库目录>
git push -u origin zhangyiqun_v2
```

`-u` 会把本地分支的上游设为 `origin/zhangyiqun_v2`，之后直接 `git push` 即可。

---

### 2. 为什么某个仓库没出现在结果里？

可能原因：

1. 它在默认排除列表里（`exercise`、`compare_v1`、`algorithm_answer_framework`）；
2. 它不是 git 仓库（没有 `.git`）；
3. 你点名时写错了名字（脚本会提示“不是 git 仓库，跳过”）；
4. 你只点名了其他仓库，脚本就不会扫描全部。

---

### 3. “工作区不干净”到底指什么？怎么查？

指**已跟踪文件**有修改、删除或暂存，但还没提交。

查看：

```bash
cd <仓库目录>
git status
```

或只看机器可读的简版：

```bash
git status --short
```

输出示例：

```
 M src/main.py        # 修改未暂存
M  src/main.py        # 已暂存
 D old_file.py        # 删除未暂存
?? notes.txt          # 未跟踪（脚本不算它脏）
```

未跟踪的 `??` 不会让脚本跳过。要让它也参与“脏”判断，需要修改脚本，目前没有这个选项。

---

### 4. 加了 `--stash`，我的改动去哪了？

在 stash 抽屉里：

```bash
cd <仓库目录>
git stash list
```

会看到类似：

```
stash@{0}: On zhangyiqun_v2: merge_from_master auto-stash 2026-10-21 10:30:00
```

恢复正常情况脚本已经自动 `pop` 了；如果状态是 `stash-conflict` 或 `conflict`，需要手工：

```bash
git stash pop
# 解决冲突后
git add <文件>
```

`pop` 成功会自动删除该 stash 条目；冲突时条目保留，解决后可再次 `pop`。

---

### 5. 冲突时我的版本被 master 覆盖了，还能找回吗？

**能。** 分两种情况。

**情况一：脚本已经提交了 merge commit（状态 `merged-master`）**

merge commit 有两个父提交：

- `HEAD^1` = 合并前的目标分支（你的版本，E）；
- `HEAD^2` = 被合并的 origin/master（D）。

查看你原来的文件：

```bash
git show HEAD^1:path/to/file.py
```

把某个文件恢复成你的版本：

```bash
git checkout HEAD^1 -- path/to/file.py
git add path/to/file.py
git commit -m "restore my version of file.py"
```

**情况二：merge 还没提交（状态 `conflict`）**

冲突现场还在，`HEAD` 仍指向合并前的目标分支。你原来的版本就是：

```bash
git show HEAD:path/to/file.py
```

或者直接看冲突标记的 `<<<<<<< HEAD` 那一段。

**注意：** “master 胜出”是脚本的既定策略，冲突文件在 merge commit 里就是 master 版本。想保留自己的版本，应该在运行前使用 `--keep-conflict`，手工解决。

---

### 6. 我想撤销这次合并，怎么办？

**先判断当前状态。**

**A. merge 还没完成（状态 `conflict`，`MERGE_HEAD` 还在）**

```bash
cd <仓库目录>
git merge --abort
```

回到 merge 之前的状态。如果之前 stash 过：

```bash
git stash pop
```

**B. merge 已经提交（状态 `merged` / `merged-master` / `ff`）**

git 在 merge 前会把原来的位置记到 `ORIG_HEAD`，可以：

```bash
git reset --hard ORIG_HEAD
```

**警告：**

- 这会丢弃 merge 之后的所有提交和已跟踪文件改动；
- 不会删除未跟踪文件；
- 执行前先看一眼 `git reflog`，确认没有别的提交会被一起丢掉。

更保守的方式是“反向提交”（保留历史）：

```bash
git revert -m 1 HEAD
```

`-m 1` 表示以第一父提交（你的原分支）为主来撤销这次合并。这是进阶操作，不确定时先备份或问人。

---

### 7. 为什么新建的 `zhangyiqun_v2` 显示跟踪 `origin/master`？

因为脚本用的是：

```bash
git checkout -b zhangyiqun_v2 origin/master
```

当起点是一个**远端跟踪分支**时，git 默认会把新分支的上游设为它。于是：

```bash
git status
# On branch zhangyiqun_v2
# Your branch is up to date with 'origin/master'.
```

这通常不是你想要的上游。两种修正：

**方式一：解除上游**

```bash
git branch --unset-upstream
```

**方式二：第一次推送时重设**

```bash
git push -u origin zhangyiqun_v2
```

`-u` 会把上游改成 `origin/zhangyiqun_v2`。

如果希望脚本从源头避免，可以把创建分支那行改成：

```bash
git checkout --no-track -b "$target" "$source_ref"
```

---

### 8. 为什么 dry-run 还要联网？

因为“落后几个提交”“能不能快进”必须基于最新的 `origin/master` 计算。不 fetch 的话，预览的可能是过时状态。

dry-run 只保证**不改本地分支、不改工作区、不提交**，但**会更新 `origin/*` 远端快照**。

---

### 9. 能只处理一个仓库吗？

可以：

```bash
./merge_from_master.sh feature_projects
```

也可以一次点名多个：

```bash
./merge_from_master.sh feature_projects monitoring sd_skills
```

点名时，仓库名相对于工作区根目录；也可以写绝对路径。

---

### 10. 为什么在 master 上不自动产生 merge commit？

如果目标分支就是 master，而本地 master 和远端 master 已经分叉，脚本会跳过，提示“需手工 rebase”。

原因：master 是共享主分支，自动生成 merge commit 会让历史变复杂；分叉通常意味着本地有不该有的提交，应该人工判断是 rebase、reset 还是保留。

---

### 11. 一个仓库失败，会影响其他仓库吗？

不会。脚本对每个仓库独立处理，失败只记录，继续下一个。最后通过汇总表和退出码告诉你哪些需要处理。

---

### 12. 仓库只有本地分支、远端没有 `zhangyiqun_v2`，会怎样？

- 本地有 → 直接切过去，正常合并；
- 本地没有、远端没有 → 基于 master 新建；
- 本地没有、远端有 → 新建本地跟踪分支。

三种情况都不会 push，所以远端不会自动多出这个分支。

---

### 13. 想合并 `main` 而不是 `master` 怎么办？

```bash
./merge_from_master.sh --source main
```

注意：显式指定后，脚本**不会再自动回退**。如果某个仓库没有 `origin/main`，该仓库会报 `error`，而不是悄悄改用 master。

---

### 14. 冲突时我想自己解决，不想让 master 覆盖，怎么办？

```bash
./merge_from_master.sh --keep-conflict
```

脚本会保留冲突标记和 `MERGE_HEAD`，然后停下。你进仓库：

```bash
git status                  # 看冲突文件
# 编辑文件，删掉 <<<<<<< ======= >>>>>>> 标记，留下想要的内容
git add <文件>
git commit --no-edit
```

如果之前用了 `--stash`，提交后再：

```bash
git stash pop
```

---

## 7. 给小白的安全操作清单

### 运行前

1. **先预览：**
    
    ```bash
    ./merge_from_master.sh --dry-run
    ```
    
2. 看汇总表，重点看：
    - 哪些会 `skipped`（工作区脏、有未完成操作）；
    - 哪些会 `created`（要新建分支）；
    - 哪些会 `merged`（会产生合并提交）。
3. 对 `skipped` 的仓库，逐个 `git status` 看看有什么改动，决定：
    - 提交；
    - `git stash`；
    - 确实不要了再丢弃（**这一步不可逆，务必确认**）。

### 运行中

1. 建议加 `--stash`，避免因为小改动导致整个仓库被跳过；
2. 第一次跑不要加 `--keep-conflict`，先用默认的 master 胜出把流程走通；
3. 看清楚每个仓库的 `[INFO]` 行，确认切到了正确的目标分支。

### 运行后

1. 看汇总表，确认没有 `error` / `conflict` / `stash-conflict`；
2. 抽查几个仓库：
    
    ```bash
    cd <仓库>
    git branch --show-current
    git log --oneline --graph --decorate -10
    git status
    ```
    
3. 确认无误后再推送：
    
    ```bash
    git push -u origin zhangyiqun_v2
    ```
    

### 任何时候都不要

- 在仓库有未完成 merge/rebase 时强行再跑脚本（脚本会跳过，但别手工绕过）；
- 看到 `error` 就直接 `git reset --hard`，先读错误原因；
- 把 `--no-exclude` 当成日常选项（会把文档/练习目录也卷进来）。

---

## 8. 一页速查表

| 我想…… | 命令 |
| --- | --- |
| 看看会发生什么，不动手 | `./merge_from_master.sh --dry-run` |
| 正常同步所有仓库 | `./merge_from_master.sh` |
| 只同步一个仓库 | `./merge_from_master.sh feature_projects` |
| 工作区有改动也继续 | `./merge_from_master.sh --stash` |
| 冲突时自己解决 | `./merge_from_master.sh --keep-conflict` |
| 合并到各仓库当前分支 | `./merge_from_master.sh --target current` |
| 源分支用 main | `./merge_from_master.sh --source main` |
| 连排除目录也处理 | `./merge_from_master.sh --no-exclude` |
| 查看某仓库状态 | `cd <仓库> && git status` |
| 查看分支历史 | `cd <仓库> && git log --oneline --graph --decorate -10` |
| 查看 stash | `cd <仓库> && git stash list` |
| 恢复 stash | `cd <仓库> && git stash pop` |
| 中止未完成的 merge | `cd <仓库> && git merge --abort` |
| 撤销已完成的 merge | `cd <仓库> && git reset --hard ORIG_HEAD`（谨慎） |
| 找回冲突时自己的版本 | `cd <仓库> && git show HEAD^1:<文件路径>` |
| 解除错误的上游 | `cd <仓库> && git branch --unset-upstream` |
| 推送新分支 | `cd <仓库> && git push -u origin zhangyiqun_v2` |

---

## 附：术语小抄

| 术语 | 一句话解释 |
| --- | --- |
| 仓库 | 带 `.git` 的项目目录，保存全部历史 |
| 工作区 | 你正在看和改的文件 |
| 暂存区 | 下次提交会包含的改动清单 |
| 提交 | 一次完整快照，有唯一编号和父提交 |
| 分支 | 指向某个提交、会移动的书签 |
| HEAD | 你当前所在的位置 |
| 远端 / origin | 服务器上的仓库 / 它的默认名字 |
| `origin/master` | 你电脑上对“服务器 master”的快照，由 fetch 更新 |
| fetch | 只下载更新远端快照，不动工作区 |
| pull | fetch + merge，会改工作区 |
| merge | 把另一条分支的提交合并进来 |
| 快进 / ff | 目标分支没有自己的提交，书签直接前移 |
| merge commit | 双方都有新提交时创建的、有两个父提交的新提交 |
| 冲突 | 两边改了同一处，git 无法自动决定 |
| stash | 把未提交改动临时收进抽屉 |
| detached HEAD | HEAD 直接指向提交，不在任何分支上 |
| `MERGE_HEAD` | git 在合并进行中放的“便签” |
| upstream / 上游 | 本地分支默认对应的远端分支 |
| rebase | 把一串提交“搬到”另一个起点上，会改写提交编号 |
| `ORIG_HEAD` | 危险操作前 git 记录的原位置，常用于撤销 |
| reflog | HEAD 的移动日志，误操作后的救命工具 |