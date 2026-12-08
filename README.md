# ✍️ 基于 KNN 算法的手写数字识别系统（自定义训练集版）

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Flask](https://img.shields.io/badge/Flask-2.x-green)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.x-orange)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

这是一个基于 **K 近邻（KNN）** 算法的手写数字识别 Web 应用。用户可以直接在网页的 8×8 网格中涂画数字，系统会通过 Flask 后端调用 KNN 算法进行实时识别。

> 💡 **项目背景**：传统的 KNN 实验通常直接使用 `sklearn` 自带的数据集，但这会导致“自己画的数字认不出”（因为数据分布偏移）。本项目提供了一个**前端数据采集模块**，允许用户“自己画、自己存、自己测”，直观地展示了 KNN 的优缺点以及数据分布对模型的决定性影响。

---

## ✨ 核心功能

- **交互式画板**：基于 HTML5 + JavaScript 的 8×8 像素网格，支持鼠标拖拽涂画。
- **自定义训练集**：左侧画板可实时保存样本到本地 `CSV` 文件，构建符合自己书写习惯的数据集。
- **实时 KNN 识别**：右侧画板输入数字，后端计算欧氏距离并通过距离加权投票输出预测结果与置信度。
- **轻量化部署**：无需复杂的前端框架和数据库，一个 Python 文件即可启动完整服务。

---

## 🛠️ 技术栈

- **前端**：HTML5, CSS3, JavaScript (原生 Fetch API)
- **后端**：Python 3, Flask
- **数据处理**：NumPy, Pandas
- **机器学习**：Scikit-learn（仅用于初步对比实验，核心 KNN 为手写实现）

---

## 🚀 快速开始

### 1. 克隆项目
```bash
git clone https://github.com/your-username/knn-digit-recognition.git
cd knn-digit-recognition
2. 安装依赖
确保你安装了 Python 3.8+，然后运行：

bash
pip install flask scikit-learn numpy pandas
3. 启动服务
bash
python app.py
启动后，在浏览器中访问：http://127.0.0.1:5000

📖 使用指南
采集数据（左侧面板）：

在下拉框选择一个数字标签（如 3）。

在左侧 8×8 网格中画一个数字。

点击 “保存样本”（系统会自动写入 my_digits.csv）。

建议每个数字画 5~10 张不同粗细、位置的样本，总共攒够 50 条以上数据。

测试识别（右侧面板）：

在右侧网格画一个数字。

点击 “识别”，页面底部将显示预测结果和置信度。
