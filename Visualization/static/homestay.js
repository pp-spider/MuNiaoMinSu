
document.addEventListener('DOMContentLoaded', function() {
    const menuItems = document.querySelectorAll('.menu-item');
    const dashboard = document.getElementById('dashboard');
    const loadingOverlay = document.getElementById('loadingOverlay');

    // 模拟数据加载延迟
    setTimeout(() => {
        loadingOverlay.style.display = 'none';

        // 显示卡片动画
        const cards = dashboard.querySelectorAll('.card');
        cards.forEach((card, index) => {
            setTimeout(() => {
                card.classList.add('visible');
            }, index * 200);
        });

        // 加载图表
        loadCharts();
    }, 1500);

    // 菜单点击事件
    menuItems.forEach(item => {
        item.addEventListener('click', function() {
            // 移除所有菜单项的active类
            menuItems.forEach(mi => mi.classList.remove('active'));

            // 为当前点击的菜单项添加active类
            this.classList.add('active');

            // 重新显示加载动画
            loadingOverlay.style.display = 'flex';

            // 模拟加载延迟后显示内容
            setTimeout(() => {
                loadingOverlay.style.display = 'none';

                // 重新应用卡片动画
                const cards = dashboard.querySelectorAll('.card');
                cards.forEach((card, index) => {
                    card.classList.remove('visible');
                    setTimeout(() => {
                        card.classList.add('visible');
                    }, index * 200);
                });

                // 重新加载图表
                loadCharts();
            }, 1000);
        });
    });

    // 加载图表函数
    function loadCharts() {
        // 使用 AJAX 请求从后端获取图表数据
        fetch('/get_charts')
            .then(response => response.json())
            .then(data => {
                // 假设后端返回的 data 包含四个图表的 HTML 代码
                // document.getElementById('chart1').innerHTML = data.chart1;
                // document.getElementById('chart2').innerHTML = data.chart2;
                // document.getElementById('chart3').innerHTML = data.chart3;
                // document.getElementById('chart4').innerHTML = data.chart4;

                // 执行 pyecharts 的渲染函数
                window.dispatchEvent(new Event('resize'));
            })
            .catch(error => {
                console.error('Error loading charts:', error);
            });
    }
});
