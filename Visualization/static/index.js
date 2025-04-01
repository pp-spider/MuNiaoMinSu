
document.addEventListener('DOMContentLoaded', function() {
    const menuItems = document.querySelectorAll('.menu-item');
    const dashboard_overview = document.getElementById('dashboard_overview');
    const sentiment_dashboard = document.getElementById('sentiment_dashboard');
    const mainContents = document.querySelectorAll(".main-content");
    const chatMessages = document.getElementById('chatMessages');
    const messageInput = document.getElementById('messageInput');
    const sendButton = document.getElementById('sendButton');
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

    // 模拟后端处理并回复
    function simulateBackendResponse(userMessage) {
        fetch('/analyze_sentiment', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ comment: userMessage })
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
