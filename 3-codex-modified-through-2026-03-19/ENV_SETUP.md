# sar3d 环境说明

这个项目不是标准的一键安装仓库，当前目录里也没有完整的 `requirements.txt`。

## 当前状态

已经装好的内容：

- Python 3.10.11: `C:\Python310\python.exe`
- 独立虚拟环境: `C:\venvs\sar3d-py310`
- C++ Build Tools: `C:\BuildTools`
- 已安装常用依赖:
  - `numpy`
  - `pandas`
  - `matplotlib`
  - `tqdm`
  - `Pillow`
  - `tensorboard`
  - `plotly`
  - `torch==2.4.1+cpu`
  - `torchvision==0.19.1+cpu`
  - `pytorch3d==0.7.9`

## 为什么环境装在英文路径

这个项目所在目录包含中文路径。Windows 下 `PyTorch3D` 和 `PyTorch` 的 C++ 扩展在编译时对非 ASCII 路径非常脆弱，所以虚拟环境和构建目录都放到了英文路径下。

## 运行前必须设置的环境变量

这个系统用户目录的默认临时路径对部分 Python 包不稳定，尤其是：

- `matplotlib`
- `iopath`
- `portalocker`

运行前建议固定设置：

```powershell
$env:TEMP='C:\t'
$env:TMP='C:\t'
$env:MPLCONFIGDIR='C:\m'
```

项目里已经提供了辅助脚本：

- [run_python_in_sar3d_env.ps1](/E:/雷达信号处理/sar3d-main/run_python_in_sar3d_env.ps1)
- [run_shell_in_sar3d_env.ps1](/E:/雷达信号处理/sar3d-main/run_shell_in_sar3d_env.ps1)

## 推荐使用方式

直接运行 Python 命令：

```powershell
.\run_python_in_sar3d_env.ps1 -c "import torch, pytorch3d; print(torch.__version__, pytorch3d.__version__)"
```

打开一个已经带好环境变量的 PowerShell：

```powershell
.\run_shell_in_sar3d_env.ps1
```

进入后如果你想运行脚本，可以用：

```powershell
C:\venvs\sar3d-py310\Scripts\python.exe gaofen.py
```

## CUDA 说明

这台机器有 NVIDIA GPU，但当前环境装的是 CPU 版 `torch`。

原因不是显卡不行，而是优先保证 Windows + PyTorch3D 先稳定跑通。后续如果确认项目代码完整，再考虑升级成 CUDA 方案。

## 当前剩余阻塞点

环境已经基本装好，但项目核心代码还依赖公开版 `PyTorch3D` 里没有的自定义类：

- `SARDirectionalLights`
- `SARSoftPhongShader`

对应引用位置在：

- [EPcode/SARNNSim2.py:28](/E:/雷达信号处理/sar3d-main/EPcode/SARNNSim2.py#L28)
- [EPcode/SARNNSim2.py:30](/E:/雷达信号处理/sar3d-main/EPcode/SARNNSim2.py#L30)

这说明仓库大概率原本依赖一个被作者改过的 `PyTorch3D` 版本，或者缺少自定义 shader/light 文件。也就是说：

- 现在不是“环境没装好”
- 而是“项目代码还缺自定义实现”

## 先跑哪个脚本

新手建议先尝试这两个生成脚本，而不是训练脚本：

- [gaofen.py](/E:/雷达信号处理/sar3d-main/gaofen.py)
- [gaofennew.py](/E:/雷达信号处理/sar3d-main/gaofennew.py)

但在补齐 `SARDirectionalLights` / `SARSoftPhongShader` 之前，核心渲染链还不能完整运行。
