
document.addEventListener('DOMContentLoaded', function() {
    const menuItems = document.querySelectorAll('.menu-item');
    const dashboard_overview = document.getElementById('dashboard_overview');
    const sentiment_dashboard = document.getElementById('sentiment_dashboard');
    const mainContents = document.querySelectorAll(".main-content");
    const chatMessages = document.getElementById('chatMessages');
    const messageInput = document.getElementById('message-input');
    const sendButton = document.getElementById('send-button');
    const exampleButton = document.getElementById('example-button');
    const modelSelect = document.getElementById('model-select');
    const wordSegmentationContent = document.getElementById('word-segmentation-content');
    const modelChart = document.getElementById('model-chart');
    const accuracy_value = document.getElementById('accuracy-value');
    const acu_value = document.getElementById('acu-value');
    const f1_value = document.getElementById('f1-value');
    const galleryItems = document.querySelectorAll('.gallery-item');
    const modal = document.getElementById('imageModal');
    const modalImg = document.getElementById('modalImage');
    const closeModal = document.getElementById('closeModal');
    const dataDisplayContent = document.getElementById('dataDisplayContent')
    const stopitBtn = document.getElementById('stopitBtn')
    // const dashboard = document.getElementById('dashboard');
    // const loadingOverlay = document.getElementById('loadingOverlay');

    // 检查ECharts是否加载成功
    if (typeof echarts === 'undefined') {
        console.error('ECharts库加载失败，请检查文件路径');
    } else {
        console.log('ECharts库加载成功');
    }

    // 检查地图数据是否加载成功
    if (typeof echarts.getMap('china') === 'undefined') {
        console.error('中国地图数据加载失败，请检查china.js文件路径');
    } else {
        console.log('中国地图数据加载成功');
    }

    // 初始化ECharts
    var myChart = echarts.init(document.getElementById('main'));

    // 配置项
    var option = {
        title: {
            text: '中国地图',
            left: 'center'
        },
        tooltip: {
            trigger: 'item',
            formatter: '{b}'
        },
        visualMap: {
            show: false
        },
        series: [
            {
                name: '省份',
                type: 'map',
                map: 'china',
                roam: true,
                label: {
                    show: true
                },
                itemStyle: {
                    areaColor: '#b7ba6b',
                    borderColor: '#ccc'
                },
                emphasis: {
                    itemStyle: {
                        areaColor: '#b2d235'
                    }
                }
            }
        ]
    };

    // 使用配置项渲染图表
    myChart.setOption(option);

    // 窗口大小变化时重新调整图表大小
    window.addEventListener('resize', function() {
        myChart.resize();
    });

    // 监听地图点击事件
    myChart.on('click', function(params) {
        if (params.componentType === 'series') {
            document.getElementById('selectedProvince').value = params.name;
        }
    });

    // 提交按钮点击事件
    document.getElementById('submitBtn').addEventListener('click', function() {
        var selectedProvince = document.getElementById('selectedProvince').value;
        if (!selectedProvince) {
            alert('请先选择一个省份');
            return;
        }

        // 模拟AJAX请求，将省份名称发送到后端
        // 这里使用fetch API，你可以根据实际需求替换为其他方式
        fetch('/data/crawl/start',{
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                province: selectedProvince
            })
        })
          .then(response => {
            // 检查响应是否成功
            if (!response.ok) {
              throw new Error('Network response was not ok');
            }
            // 读取响应流
            return response.body;
          })
          .then(body => {
            // 创建一个读取器
            const reader = body.getReader();
            // 读取数据
            return new ReadableStream({
              start(controller) {
                function read() {
                  reader.read().then(({ done, value }) => {
                    if (done) {
                      controller.close();
                      return;
                    }
                    // 将读取到的数据推送到流中
                    controller.enqueue(value);
                    read();
                  });
                }
                read();
              }
            }).getReader();
          })
          .then(reader => {
            // 逐块读取数据
            reader.read().then(function process({ done, value }) {
              if (done) return;
              const decodedData = new TextDecoder().decode(value);
              const newDataElement = document.createElement('div');
              newDataElement.className = 'data-item_';
              newDataElement.textContent = decodedData;
              newDataElement.classList.add('show');
              const dataDisplayContent = document.getElementById('dataDisplayContent');
              dataDisplayContent.appendChild(newDataElement);
              return reader.read().then(process);
            });
          })
          .catch(error => {
            console.error('Error:', error);
          });
    });

    stopitBtn.addEventListener('click', function() {
        fetch('/data/crawl/stop')
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok ' + response.statusText);
            }
            return response.text(); // 假设返回的是JSON格式
        })
        .then(data => {
            console.log(data)
        })
        .catch(error => {
            console.error('Error:', error);
        });
    })

    //模型图片放大功能
    // 为每个图片项添加点击事件
    galleryItems.forEach(item => {
        item.addEventListener('click', function() {
            // 获取大图的URL
            const imgSrc = this.getAttribute('data-src');

            // 设置模态框中的图片
            modalImg.src = imgSrc;

            // 显示模态框
            modal.style.display = 'flex';
        });
    });

    // 关闭模态框
    closeModal.addEventListener('click', function() {
        modal.style.display = 'none';
    });

    // 点击模态框外部区域也关闭模态框
    window.addEventListener('click', function(event) {
        if (event.target === modal) {
            modal.style.display = 'none';
        }
    });

    // 按ESC键关闭模态框
    window.addEventListener('keydown', function(event) {
        if (event.key === 'Escape' && modal.style.display === 'flex') {
            modal.style.display = 'none';
        }
    });

    // 模型性能数据
    let modelPerformance = {
        bilstm: {
            accuracy: 0.00,
            acu: 0.00,
            f1: 0.00
        },
        bilstma: {
            accuracy: 0.00,
            acu: 0.00,
            f1: 0.00
        },
        bilstmb: {
            accuracy: 0.00,
            acu: 0.00,
            f1: 0.00
        }
    };

    fetch('/models/results')
    .then(response => {
        if (!response.ok) {
            throw new Error('Network response was not ok ' + response.statusText);
        }
        return response.json(); // 假设返回的是JSON格式
    })
    .then(data => {
        console.log(data);
        data.forEach(ele => {
            if (ele.model_name === "BILSTM"){
                modelPerformance.bilstm.accuracy = ele.test_accuracy;
                modelPerformance.bilstm.acu = ele.test_auroc;
                modelPerformance.bilstm.f1 = ele.test_f1;
            }
            if (ele.model_name === "BILSTM_BERT_MULTI_ATTENTION"){
                modelPerformance.bilstmb.accuracy = ele.test_accuracy;
                modelPerformance.bilstmb.acu = ele.test_auroc;
                modelPerformance.bilstmb.f1 = ele.test_f1;
            }
            if (ele.model_name === "BILSTM_MULTI_ATTENTION"){
                modelPerformance.bilstma.accuracy = ele.test_accuracy;
                modelPerformance.bilstma.acu = ele.test_auroc;
                modelPerformance.bilstma.f1 = ele.test_f1;
            }
        });
        // 初始化
        updateModelInfo(modelSelect.value);
    })
    .catch(error => {
        console.error('Error:', error);
    });

    // 定义一个函数来更新时间
    function updateDate(newDate) {
        // 获取包含日期的 <span> 元素
        const dateSpans = document.querySelectorAll('.date-range span');
       dateSpans.forEach(span => {
            span.textContent = `数据更新时间: ${newDate}`;
        });
    }


    setInterval(() => {
        const now = new Date().toISOString().split('T')[0]; // 获取当前日期，格式为 YYYY-MM-DD
        updateDate(now);
    }, 86400000); // 每天更新一次

    updateDate(new Date().toISOString().split('T')[0]);

    // 价格区间分析指标
    function updatePriceData(data) {
        const price_range = document.getElementById('price_range')
        const dataValues = price_range.querySelectorAll('.data-value')
        dataValues[0].textContent = `${data['total']}`;
        dataValues[1].textContent = `${data['min']}`;
        dataValues[2].textContent = `${data['avg']}`;
        dataValues[3].textContent = `${data['max']}`;
    }

    fetch('/prices')
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok ' + response.statusText);
            }
            return response.json(); // 假设返回的是JSON格式
        })
        .then(data => {
            console.log(data);
            updatePriceData(data);
        })
        .catch(error => {
            console.error('Error:', error);
        });

    // 情感分析指标

    function updateSentimentData(data) {
        const sentiment_card = document.getElementById('sentiment_card');
        const dataValues = sentiment_card.querySelectorAll('.data-value');
        const rate = data['comment_rate'];
        const labels = data['labels'];
        const total_comment = labels['positive'] + labels['negative'];
        const positive = (labels['positive'] / total_comment * 100).toFixed(2);
        const negative = (labels['negative'] / total_comment * 100).toFixed(2);
        dataValues[0].textContent = `${total_comment}`;
        dataValues[1].textContent = `${positive}%`;
        dataValues[2].textContent = `${negative}%`;
        dataValues[3].textContent = `${rate}`;
    }

    fetch('/sentiments')
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok ' + response.statusText);
            }
            return response.json(); // 假设返回的是JSON格式
        })
        .then(data => {
            // console.log(data);
            updateSentimentData(data);
        })
        .catch(error => {
            console.error('Error:', error);
        });


    // 名宿类型指标
    function updateTypeData(data) {
        const room_type = document.getElementById('room_type')
        const dataItems = room_type.querySelectorAll('.data-item')
        dataItems.forEach((item, index) => {
            item.querySelector('.data-value').textContent = data[index][1]+"￥"
            item.querySelector('.data-label').textContent = data[index][0]
        })
    }

    fetch('/roomtype')
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok ' + response.statusText);
            }
            return response.json(); // 假设返回的是JSON格式
        })
        .then(data => {
            console.log(data);
            updateTypeData(data);
        })
        .catch(error => {
            console.error('Error:', error);
        });


    // 地图民宿分布
    function updateMapData(data) {
        const map_room = document.getElementById('map_room')
        const dataItems = map_room.querySelectorAll('.data-item')
        dataItems.forEach((item, index) => {
            item.querySelector('.data-value').textContent = data[index][1]+"￥"
            item.querySelector('.data-label').textContent = data[index][0]
        })
    }

    fetch('/mapdistribution')
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok ' + response.statusText);
            }
            return response.json(); // 假设返回的是JSON格式
        })
        .then(data => {
            console.log(data);
            updateMapData(data);
        })
        .catch(error => {
            console.error('Error:', error);
        });

    // 默认显示第一个页面
    mainContents[0].style.display = "block";
    for (let i = 1; i < mainContents.length; i++) {
        mainContents[i].style.display = "none";
    }

    // 显示卡片动画
    const cards = dashboard_overview.querySelectorAll('.card');
    cards.forEach((card, index) => {
        card.classList.remove('visible');
        setTimeout(() => {
            cards.forEach((card) => {
                card.classList.add('visible');  // 重新添加 visible 类
            });
        }, 10);
    });

    //机器人提示词
    const now_ = new Date();
    const timeString_ = `${now_.getHours()}:${now_.getMinutes().toString().padStart(2, '0')}`;

    // 点击示例按钮
    // 示例情感分析数据
    const sampleSentences = [
        "这家民宿的环境非常好，服务也很贴心，强烈推荐！",
        "房间有点小，价格也不便宜，不太满意。",
        "真的照骗骗骗。",
        "位置很好，交通方便，房东人很好，推荐",
        "图片与房间不符合。",
        "很方便，距离游乐园北门很静，到北门不开，所以很安静。到动物园和游乐园其他门也很方便，网约车都很方便。房间相当宽敞，干净，封闭小区，也很安全。"
    ];
    exampleButton.addEventListener('click', () => {
        messageInput.value = sampleSentences[Math.floor(Math.random() * sampleSentences.length)];
    });

    // 添加机器人回复
    const botMessageElement = document.createElement('div');
    botMessageElement.className = 'message bot';
    botMessageElement.innerHTML = `
        <img src="../static/Robot.png" alt="机器人头像" class="message-avatar">
        <div class="message-content">
            <div class="message-text">您好！请在下方输入您想分析的评论或文本，我将为您分析情感倾向。</div>
            <div class="message-time">${timeString_}</div>
        </div>
    `;

    chatMessages.appendChild(botMessageElement);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    const botMessageElement1 = document.createElement('div');
    botMessageElement1.className = 'message bot';
    botMessageElement1.innerHTML = `
        <img src="../static/Robot.png" alt="机器人头像" class="message-avatar">
        <div class="message-content">
            <div class="message-text">欢迎使用情感分析助手！您可以点击"示例"按钮查看示例文本，或直接输入您的评论进行分析。。</div>
            <div class="message-time">${timeString_}</div>
        </div>
    `;
    chatMessages.appendChild(botMessageElement1);
    chatMessages.scrollTop = chatMessages.scrollHeight;


    // 菜单点击事件
    menuItems.forEach(item => {
        item.addEventListener('click', function() {
            // 移除所有菜单项的active类
            menuItems.forEach(mi => mi.classList.remove('active'));

            // 为当前点击的菜单项添加active类
            this.classList.add('active');

            const viewName = item.getAttribute("data-view");

            // 隐藏所有主内容区
            mainContents.forEach((content) => {
                content.style.display = "none";
            });

            // 显示对应的主内容区
            const targetContent = document.getElementById(viewName);
            if (targetContent) {
                // targetContent.style.display = "block";
                // 重新应用卡片动画
                const cards = targetContent.querySelectorAll('.card');
                console.log(cards);
                targetContent.style.display = "block";
                cards.forEach((card, index) => {
                    card.classList.remove('visible');
                    setTimeout(() => {
                        cards.forEach((card) => {
                            card.classList.add('visible');  // 重新添加 visible 类
                        });
                    }, 10);
                });
            }
        });
    });

    sendButton.addEventListener('click', sendMessage);

    messageInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    // 模拟发送消息
    function sendMessage() {
        const messageText = messageInput.value.trim();
        if (messageText) {
            const now = new Date();
            const timeString = `${now.getHours()}:${now.getMinutes().toString().padStart(2, '0')}`;

            // 添加用户消息
            const userMessageElement = document.createElement('div');
            userMessageElement.className = 'message user';
            userMessageElement.innerHTML = `
                <img src="../static/User.png" alt="用户头像" class="message-avatar">
                <div class="message-content">
                    <div class="message-text">${messageText}</div>
                    <div class="message-time">${timeString}</div>
                </div>
            `;

            chatMessages.appendChild(userMessageElement);
            messageInput.value = '';
            chatMessages.scrollTop = chatMessages.scrollHeight;

            // 模拟后端处理并回复
            simulateBackendResponse(messageText);
        }
    }

    // 更新分词展示
    function updateWordSegmentation(words) {
        wordSegmentationContent.innerHTML = '';
        words.forEach(word => {
            if (word) {
                const wordItem = document.createElement('div');
                wordItem.className = 'word-item';
                wordItem.textContent = word;
                wordSegmentationContent.appendChild(wordItem);
            }
        });
    }

    // 更新模型信息
    function updateModelInfo(model) {
        const performance = modelPerformance[model];
        accuracy_value.textContent = performance.accuracy.toFixed(2)+"%";
        acu_value.textContent = performance.acu.toFixed(3);
        f1_value.textContent = performance.f1.toFixed(3);
    }

    modelSelect.addEventListener('change', () => {
            updateModelInfo(modelSelect.value);
        });


    // 模拟后端处理并回复
    function simulateBackendResponse(userMessage) {
        fetch('/analyze_sentiment', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ comment: userMessage, model: modelSelect.value })
        })
        .then(response => response.json())
        .then(data => {
            console.log(data)
            const botResponse = data.sentiment === "negative" ? "情感判断为：消极的" : "情感判断为：积极的"
            const now = new Date();
            const timeString = `${now.getHours()}:${now.getMinutes().toString().padStart(2, '0')}`;


            // 添加机器人回复
            const botMessageElement = document.createElement('div');
            botMessageElement.className = 'message bot';
            botMessageElement.innerHTML = `
                <img src="../static/Robot.png" alt="机器人头像" class="message-avatar">
                <div class="message-content">
                    <div class="message-text">${botResponse}</div>
                    <div class="message-time">${timeString}</div>
                </div>
            `;

            chatMessages.appendChild(botMessageElement);
            chatMessages.scrollTop = chatMessages.scrollHeight;

            updateWordSegmentation(data.words)

        })
        .catch(error => {
            const botResponse = "系统判断出错！"
            const now = new Date();
            const timeString = `${now.getHours()}:${now.getMinutes().toString().padStart(2, '0')}`;


            // 添加机器人回复
            const botMessageElement = document.createElement('div');
            botMessageElement.className = 'message bot';
            botMessageElement.innerHTML = `
                <img src="../static/Robot.png" alt="机器人头像" class="message-avatar">
                <div class="message-content">
                    <div class="message-text">${botResponse}</div>
                    <div class="message-time">${timeString}</div>
                </div>
            `;

            chatMessages.appendChild(botMessageElement);
            chatMessages.scrollTop = chatMessages.scrollHeight;
        });

    }
});
