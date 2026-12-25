# 第 8 章 · PyCharm集成Gitee（码云）

> [!note] 🎯 **本章导读**：本章讲解 PyCharm 集成 Gitee（码云）：安装插件、关联账号，以及 push、pull、clone 等远程操作。

## 8.1 PyCharm安装码云插件并关联账号

### 8.1.1 在Pycharm中安装Gitee插件

PyCharm默认不带码云插件，我们需要手动安装Gitee插件

### 1）如图所示，在PyCharm插件商店搜索Gitee，然后点击右侧的Install按钮。

![git-877b23548db6.webp](../../attachments/c769f7b0-4d00-4f49-ba3b-b429b938be58/git-877b23548db6.webp)

### 2）安装成功后，若有提示重启，则重启PyCharm

### 3）PyCharm重启以后在Version Control设置里面看到Gitee，说明码云插件安装成功

![git-80f90630d5df.webp](../../attachments/387cdd10-d7c3-41c8-bee2-d2d49e215216/git-80f90630d5df.webp)

### 4）然后在码云插件里面添加码云帐号，我们就可以用PyCharm连接码云了。

### 5）多种设置方式：

![git-c71b349519df.webp](../../attachments/68e704b3-c0fd-4e07-b7f7-ee1be1cbd96b/git-c71b349519df.webp)

### 8.1.2 关联账号

### 1）演示③：使用Token，这里需要私人令牌

- 在gitee的设置中申请。

![git-40614738957b.webp](../../attachments/a17360b4-c8d2-4aa3-8fef-62128e463a69/git-40614738957b.webp)

![git-299d7f9a435f.webp](../../attachments/de63bd13-cb46-4f26-994f-351b592004fa/git-299d7f9a435f.webp)

- 生成新令牌

![git-4e4800d8fcc0.webp](../../attachments/8054f0e6-f256-406a-b8ae-65f2c71b9868/git-4e4800d8fcc0.webp)

- 这里还可以设置令牌的权限

![git-18d504c15015.webp](../../attachments/848a4d92-3bd9-443d-8d60-144b785517c4/git-18d504c15015.webp)

- 提交后，需要填写账号密码，填上即可

![git-eb6dca154e50.webp](../../attachments/8b0bc9bb-f652-4870-9cca-1df3ab854e1c/git-eb6dca154e50.webp)

- 务必复制，并保存好令牌

![git-cc479a2464f2.webp](../../attachments/e3f9a885-dd50-4156-9e4f-faa8944c6d27/git-cc479a2464f2.webp)

- 生成好的令牌在PyCharm中填写好即可

![git-e794be118a7b.webp](../../attachments/a8b9a8d0-06f7-494a-a2bd-deab722f82ed/git-e794be118a7b.webp)

这里的is private token可以不用勾选。

### 2）演示②：使用用户名和密码的方式。此时的login必须使用邮箱。

![git-e6f94f7cd9a0.webp](../../attachments/2d9a72a3-755e-4821-827e-d0fd817ddab7/git-e6f94f7cd9a0.webp)

![git-80b6a5609d1e.webp](../../attachments/aa737676-8db5-4b12-8a04-bfd160519db8/git-80b6a5609d1e.webp)

说明：这里推荐使用方式③，避免将用户名和密码交由PyCharm保管。而且，远程推送也推荐使用令牌的方式，即方式3。

## 8.2 push：推送本地库到远程库

在PyCharm里面创建一个工程，初始化git工程，然后将代码添加到暂存区，提交到本地库，这些步骤上面已经讲过，此处不再赘述。

### 1）第1次push，需要将当前项目“共享”给Gitee，如下操作：

![git-97858c0047d9.webp](../../attachments/0a775a65-6c18-4594-bfc3-6a37120864ee/git-97858c0047d9.webp)

注意：此时不需要提前在Gitee上创建好一个远程库来接收。

### 2）填写提交到Gitee上的仓库的名称，url别名，以及必要的说明

![git-115e5635e229.webp](../../attachments/6d3d64cd-1972-4be7-a4e6-1586f836eb6e/git-115e5635e229.webp)

### 3）接着回到Gitee官网，即能看到push过来的项目

![git-4c85a2b4eb91.webp](../../attachments/859738ec-31db-4147-b8ac-8fa935045c8c/git-4c85a2b4eb91.webp)

![git-a01141bd0b4b.webp](../../attachments/c7205b94-296b-4881-ace7-3584e807ea3c/git-a01141bd0b4b.webp)

### 4）在当前仓库管理中，可以设置是否开源

![git-c5852546eb04.webp](../../attachments/0f612599-4de4-4555-a27f-5377b03873d3/git-c5852546eb04.webp)

![git-7281761db112.webp](../../attachments/165b5dcc-37f9-4a9b-af1a-4916c605404c/git-7281761db112.webp)

### 5）后续在PyCharm中修改了代码，需要先commit提交

![git-a19c17dd809b.webp](../../attachments/d307e93a-3d23-4cb8-9842-c058b0702968/git-a19c17dd809b.webp)

### 6）commit以后，还可以在如下的位置进行远程push

![git-d85fb4d64af5.webp](../../attachments/42c22ff5-b40d-4905-b54c-585b1e9b7691/git-d85fb4d64af5.webp)

![git-4048ac8d2b98.webp](../../attachments/72faa749-ab40-43c0-9a30-c14315c0b41b/git-4048ac8d2b98.webp)

### 7）去码云远程库查看更新的代码

![git-3ef467c4a99d.webp](../../attachments/3c671cb6-9788-40f6-9c0c-dbc2bfe9d1ef/git-3ef467c4a99d.webp)

## 8.3 pull：拉取远程库到本地库

### 1）在码云上直接修改代码内容，之后提交，为了进行测试

![git-6a5a8fe7a88a.webp](../../attachments/45d55586-06dd-45d3-ac78-349c00fb8bef/git-6a5a8fe7a88a.webp)

![git-362cb15e8323.webp](../../attachments/956c9173-c2c9-4939-bf4e-e31ea586b776/git-362cb15e8323.webp)

编写完以后，进行提交即可。

### 2）回到PyCharm，右键点击项目，可以将远程仓库的内容pull到本地仓库。

![git-7872654d8d80.webp](../../attachments/d9aa2d3c-3846-4b5d-99d0-5426f472d651/git-7872654d8d80.webp)

### 3）选择远程库

![git-32cac3928c96.webp](../../attachments/e3912f34-dee0-433e-b0b5-84f2465fc70c/git-32cac3928c96.webp)

### 4）pull了远程库中最新内容

![git-f8a5414119a6.webp](../../attachments/cc9e91a5-7644-4c8b-aa9c-fbb75fafb230/git-f8a5414119a6.webp)

注意：pull是拉取远端仓库代码到本地，如果远程库代码和本地库代码不一致，会自动合并，如果自动合并失败，还会涉及到手动解决冲突的问题。

![git-f7081dcd72dd.webp](../../attachments/8d0a1ec9-a8fe-4162-927c-3edb4d3873be/git-f7081dcd72dd.webp)

## 8.4 clone：克隆远程库到本地

### 1）如果clone的是Gitee上其他人的开源项目，建议先fork。

![git-b2a893b5e1f7.webp](../../attachments/17b0ad73-0dd2-43f8-92bc-15bc053e4f6a/git-b2a893b5e1f7.webp)

这里我们演示下载自己的开源项目

### 2）选择Clone

![git-81178fc80815.webp](../../attachments/9fb4bac0-9044-4043-8116-a68d71356c4b/git-81178fc80815.webp)

### 3）输入远程码云仓库地址

![git-9adcfd81461b.webp](../../attachments/66be517a-91f5-4310-ac19-5e4243b62ca0/git-9adcfd81461b.webp)

上面的地址来自于：

![git-ea8e31093a8b.webp](../../attachments/85d513f4-6bf6-4471-9de7-657257641578/git-ea8e31093a8b.webp)

![git-9aa3a5cc1bc2.webp](../../attachments/4c6e6733-de5d-4229-8742-43381d3616ff/git-9aa3a5cc1bc2.webp)

### 4）完成clone操作

![git-682bc15fadb5.webp](../../attachments/8c160638-bd37-4092-ad35-74fc3c3b9933/git-682bc15fadb5.webp)

### 5）下载下来的代码，如果修改，建议新建一个分支

![git-11634487c8f6.webp](../../attachments/53ede5bd-f297-497b-bf22-87e60257de87/git-11634487c8f6.webp)

![git-78a2f68a5e99.webp](../../attachments/aab3f9c4-ffc7-400a-b64c-d8d95d3ff4e4/git-78a2f68a5e99.webp)

### 6）在dev_01分支上修改文件，修改完以后，commit

![git-cf0d63e618cb.webp](../../attachments/b326b51d-96a7-4e16-87d7-5794df4c4845/git-cf0d63e618cb.webp)

![git-6ffcab1c8b28.webp](../../attachments/38613893-b2e8-4393-b05e-9243a4b602fa/git-6ffcab1c8b28.webp)

![git-25ed51a5cd8f.webp](../../attachments/4b035534-606b-4d26-ab05-69625d26590a/git-25ed51a5cd8f.webp)

### 7）将commit的代码提交到远程仓库。

![git-f53ec5bafbfb.webp](../../attachments/6452a33f-01f8-4bba-a477-32efc9c0a1df/git-f53ec5bafbfb.webp)

![git-06baea35870e.webp](../../attachments/4594dcee-1947-497b-9320-b4dbeacc2c47/git-06baea35870e.webp)

### 8）在Gitee上查看

![git-258d97dbb697.webp](../../attachments/de3cb764-d266-4d5c-9b91-b1b1d1131884/git-258d97dbb697.webp)

![git-272d458013a1.webp](../../attachments/43c564f7-fb2b-45c4-bf8c-dbfdd8b92371/git-272d458013a1.webp)

此外，本地的账户就可以根据远程仓库更新的代码，进行pull操作了。

## 8.5 小结

### 8.5.1 小结1：关于冲突

### 1）总结：容易冲突的操作方式

- 多个人同时操作了同一个文件
- 一个人一直写不提交
- 修改之前不更新最新代码
- 擅自修改同事代码

### 2）减少冲突的操作方式

- 养成良好的操作习惯，先pull，再修改，修改完立即commit和push
- 一定要确保自己正在修改的文件是最新版本的
- 各自开发各自的模块
- 如果要修改公共文件，一定要先确认有没有人正在修改
- 下班前一定要提交代码，上班第一件事拉取最新代码
- 一定不要擅自修改同事的代码

### 8.5.2 小结2：Git提交流程

![git-62eec8634870.webp](../../attachments/c57fda84-e5df-4502-8993-306baf0804ba/git-62eec8634870.webp)