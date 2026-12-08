from flask import Flask, request, jsonify, render_template_string
import numpy as np
import pandas as pd
import os
from collections import Counter

app = Flask(__name__)
DATA_FILE = 'my_digits.csv'

if not os.path.exists(DATA_FILE):
    df = pd.DataFrame(columns=[f'p{i}' for i in range(64)] + ['label'])
    df.to_csv(DATA_FILE, index=False)

HTML = r"""
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<title>自定义训练集的手写数字识别</title>
<style>
  body { font-family: Arial, sans-serif; background:#f5f5f5; display:flex; flex-direction:column; align-items:center; padding:20px; }
  h2 { margin-bottom:10px; }
  .container { display: flex; gap: 50px; margin-top: 20px; }
  .panel { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); text-align: center; }
  /* 修复网格显示的 CSS */
  #grid1, #grid2 { display:grid; grid-template-columns:repeat(8, 40px); grid-template-rows:repeat(8, 40px); gap:2px; background:#ccc; padding:2px; margin: 0 auto; }
  .cell { background:#fff; cursor:crosshair; }
  .cell.on { background:#222; }
  .btns { margin-top:20px; }
  button { padding:8px 18px; margin:0 6px; font-size:15px; cursor:pointer; }
  select, input { padding: 6px; font-size: 15px; margin-right: 10px; }
  #result-box { margin-top: 20px; font-size: 20px; font-weight: bold; color:#1a5fb4; min-height: 30px;}
  #status { font-size: 14px; color: #666; margin-top: 10px; }
</style>
</head>
<body>
<h2>自定义训练集 KNN 数字识别</h2>
<p>为了达到最好效果，每个数字（0-9）请至少画 5 张。</p>

<div class="container">
  <!-- 数据采集面板 -->
  <div class="panel">
    <h3>1. 采集数据</h3>
    <div id="grid1"></div> <!-- 左侧网格容器 -->
    <div class="btns">
      <label>选择标签：</label>
      <select id="label-select">
        <option value="0">0</option><option value="1">1</option>
        <option value="2">2</option><option value="3">3</option>
        <option value="4">4</option><option value="5">5</option>
        <option value="6">6</option><option value="7">7</option>
        <option value="8">8</option><option value="9">9</option>
      </select>
      <button onclick="saveSample()">保存样本</button>
      <button onclick="clearGrid(1)">清空</button>
    </div>
    <div id="status">已保存样本数：加载中...</div>
  </div>

  <!-- 识别面板 -->
  <div class="panel">
    <h3>2. 测试识别</h3>
    <div id="grid2"></div> <!-- 右侧网格容器 -->
    <div class="btns">
      <button onclick="recognize()">识别</button>
      <button onclick="clearGrid(2)">清空</button>
    </div>
    <div id="result-box">识别结果：-</div>
  </div>
</div>

<script>
const SIZE = 8;
let cells1 = [];
let cells2 = [];

function initGrid(gridId, cellsArray, gridNum) {
  const gridEl = document.getElementById(gridId);
  for (let i = 0; i < SIZE * SIZE; i++) {
    const d = document.createElement('div');
    d.className = 'cell';
    d.addEventListener('mousedown', () => paint(d));
    d.addEventListener('mouseenter', (e) => { if (e.buttons === 1) paint(d); });
    gridEl.appendChild(d); // 这一行刚才漏了，导致网格不显示
    cellsArray.push(d);
  }
}

function paint(cell) {
  cell.classList.add('on');
}

function clearGrid(gridNum) {
  const cells = gridNum === 1 ? cells1 : cells2;
  cells.forEach(c => c.classList.remove('on'));
  if (gridNum === 2) document.getElementById('result-box').textContent = '识别结果：-';
}

function getPixels(cells) {
  return cells.map(c => c.classList.contains('on') ? 1 : 0);
}

async function updateStatus() {
  const res = await fetch('/status');
  const data = await res.json();
  document.getElementById('status').textContent = `已保存样本数：${data.count} 条`;
}

async function saveSample() {
  const label = document.getElementById('label-select').value;
  const pixels = getPixels(cells1);
  if (pixels.reduce((a,b)=>a+b, 0) === 0) {
    alert("请先画图！");
    return;
  }
  await fetch('/save', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({pixels, label})
  });
  clearGrid(1);
  updateStatus();
}

async function recognize() {
  const pixels = getPixels(cells2);
  if (pixels.reduce((a,b)=>a+b, 0) === 0) {
    alert("请先画图！");
    return;
  }
  document.getElementById('result-box').textContent = '识别中...';
  const res = await fetch('/predict', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({pixels})
  });
  const data = await res.json();
  if (data.error) {
    document.getElementById('result-box').textContent = data.error;
  } else {
    document.getElementById('result-box').textContent = `识别结果：${data.digit} (置信度 ${(data.conf*100).toFixed(1)}%)`;
  }
}

// 页面加载时初始化
window.onload = () => {
    initGrid('grid1', cells1, 1);
    initGrid('grid2', cells2, 2);
    updateStatus();
};
</script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/status')
def status():
    df = pd.read_csv(DATA_FILE)
    return jsonify({'count': len(df)})

@app.route('/save', methods=['POST'])
def save():
    data = request.get_json()
    pixels = data['pixels']
    label = int(data['label'])
    
    df = pd.read_csv(DATA_FILE)
    new_row = {f'p{i}': pixels[i] for i in range(64)}
    new_row['label'] = label
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    df.to_csv(DATA_FILE, index=False)
    
    return jsonify({'status': 'ok'})

@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()
    pixels = np.array(data['pixels'], dtype=float).reshape(1, -1)
    
    df = pd.read_csv(DATA_FILE)
    if len(df) < 5:
        return jsonify({'error': '训练样本太少，请至少保存 5 条数据！'})
    
    X_train = df[[f'p{i}' for i in range(64)]].values
    y_train = df['label'].values
    
    dists = np.linalg.norm(X_train - pixels, axis=1)
    
    k = min(3, len(df))
    nn_idx = np.argsort(dists)[:k]
    nn_labels = y_train[nn_idx]
    
    eps = 1e-8
    weights = 1.0 / (dists[nn_idx] + eps)
    score = {}
    for lab, w in zip(nn_labels, weights):
        score[lab] = score.get(lab, 0) + w
        
    total = sum(score.values())
    best_lab = max(score, key=score.get)
    conf = score[best_lab] / total
    
    return jsonify({'digit': int(best_lab), 'conf': float(conf)})

if __name__ == '__main__':
    # 如果你之前运行过，可以把同目录下的 my_digits.csv 删掉重新开始
    app.run(debug=True, port=5000)