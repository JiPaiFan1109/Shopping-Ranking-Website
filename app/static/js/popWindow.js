function displayWindow () {
	/*悬浮窗口的显示,需要将display变成block*/
	document.getElementById("window").style.display = "block";
	/*将背景变暗*/
	document.getElementById("shadow").style.display = "block";
}

/*当点击调用此方法,将悬浮窗口和背景全部隐藏*/
function hideWindow () {
	document.getElementById("window").style.display = "none";
	document.getElementById("shadow").style.display = "none";
}

// 主题新增样式
$('#theme').click(function () {
	var theme = $(this).text()
	// 如果当前文字是 Dark, 则表示现在是 light 主题
	if (theme === 'Dark') {
		// 所以我们点击时
		// 要将主题切换到Dark
		$('body').removeClass('light')
		// 并且将文字修改为 Light （表示你再点击就是切换到 light 主题）
		$(this).text('Light')
	}

	// 如果当前文字是 Light, 则表示现在是 Dark 主题
	if (theme === 'Light') {
		// 所以我们点击时
		// 要将主题切换到 Light
		$('body').addClass('light')
		// 并且将文字修改为 Dark （表示你再点击就是切换到 dark 主题）
		$(this).text('Dark')
		var str = ''
		$.ajax({
			type: 'get',
			url: '/static/css/theme.css',
			success: function (res) {
				str = res
				if ($('#light').length === 0) {
					$('head').append('<style id="light">' + str + '</style>')
				}
			}
		})
	}
})