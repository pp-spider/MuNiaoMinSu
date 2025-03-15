
document.addEventListener('DOMContentLoaded', function() {
    const menuItems = document.querySelectorAll('.menu-item');
    const dashboard_overview = document.getElementById('dashboard_overview');
    const sentiment_dashboard = document.getElementById('sentiment_dashboard');
    const mainContents = document.querySelectorAll(".main-content");
    const form = document.getElementById('sentimentForm');
    const resultCard = document.getElementById('resultCard');
    const resultContent = document.getElementById('resultContent');
    const historyCard = document.getElementById('historyCard');
    const historyContent = document.getElementById('historyContent');
    // const dashboard = document.getElementById('dashboard');
    // const loadingOverlay = document.getElementById('loadingOverlay');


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
        const total_comment = labels['positive'] + labels['negative'] + labels['neutral'];
        const positive = (labels['positive'] / total_comment * 100).toFixed(2);
        const negative = (labels['negative'] / total_comment * 100).toFixed(2);
        const neutral = (labels['neutral'] / total_comment * 100).toFixed(2);
        dataValues[0].textContent = `${positive}%`;
        dataValues[1].textContent = `${neutral}%`;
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


    // 保存历史记录到 localStorage
    function saveHistory(comment, sentiment) {
        const history = JSON.parse(localStorage.getItem("sentimentHistory")) || [];
        history.push({ comment, sentiment });
        localStorage.setItem("sentimentHistory", JSON.stringify(history));
    }

    // 显示历史记录
    function displayHistory() {
        const history = JSON.parse(localStorage.getItem("sentimentHistory")) || [];
        historyContent.innerHTML = ""; // 清空历史记录区域

        if (history.length === 0) {
            historyContent.innerHTML = "<p style='text-align: center; color: #7f8c8d;'>暂无历史记录</p>";
        } else {
            history.forEach((item, index) => {
                const sentimentClass = item.sentiment === "积极" ? "positive" :
                                       item.sentiment === "消极" ? "negative" : "neutral";
                const historyItem = document.createElement("div");
                historyItem.className = "history-item";
                historyItem.innerHTML = `
                    <p><strong>评论：</strong>${item.comment}</p>
                    <p><strong>情感分析结果：</strong><span class="${sentimentClass}">${item.sentiment}</span></p>
                    <button class="delete-history" data-index="${index}">删除</button>
                `;
                historyContent.appendChild(historyItem);
            });
        }
    }

    // 模拟数据加载延迟
    // setTimeout(() => {
    //     loadingOverlay.style.display = 'none';
    //
    //     }, 5000);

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

    // 删除历史记录
    historyContent.addEventListener("click", (e) => {
        if (e.target.classList.contains("delete-history")) {
            const index = e.target.getAttribute("data-index");
            const history = JSON.parse(localStorage.getItem("sentimentHistory")) || [];
            history.splice(index, 1);
            localStorage.setItem("sentimentHistory", JSON.stringify(history));
            displayHistory(); // 更新历史记录显示
        }
    });

    form.addEventListener('submit', function(event) {
        event.preventDefault(); // 阻止表单默认提交行为

        // 获取用户输入的评论
        const comment = document.getElementById('commentInput').value.trim();
        if (!comment) {
            alert('请输入评论内容！');
            return;
        }

        // 显示加载动画（可选）
        resultContent.innerHTML = '<p style="color: #7f8c8d;">正在分析...</p>';
        resultCard.style.display = 'block';

        historyCard.style.display = 'block';

        setTimeout(() => {
            // 发送评论到后端
            fetch('/analyze_sentiment', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ comment: comment })
            })
            .then(response => response.json())
            .then(data => {
                // 显示情感分析结果
                if (data.sentiment === 'positive') {
                    resultContent.innerHTML = `<p class="positive">情感分析结果：积极</p>`;
                    saveHistory(comment, '积极');
                } else if (data.sentiment === 'negative') {
                    resultContent.innerHTML = `<p class="negative">情感分析结果：消极</p>`;
                    saveHistory(comment, '消极');
                } else {
                    resultContent.innerHTML = `<p class="neutral">情感分析结果：中性</p>`;
                    saveHistory(comment, '中性');
                }
                // 保存历史记录并更新图表
                displayHistory();

            })
            .catch(error => {
                console.error('Error:', error);
                resultContent.innerHTML = '<p style="color: #e74c3c;">情感分析失败，请稍后再试。</p>';
            });
            }, 500);
    });
    // 在页面加载时显示历史记录和更新图表
    displayHistory();
});
