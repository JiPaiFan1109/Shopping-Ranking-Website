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
var theme = window.localStorage.getItem('theme')
var themeContent = window.localStorage.getItem('themeContent')
if (!theme) theme = 'dark'
if (theme === 'light' && themeContent) {
	$('body').addClass('light')
	$("#theme").attr('data-theme', 'light').text('Dark')
	$('head').append('<style id="light">' + themeContent + '</style>')
}

$('#theme').click(function () {
	var theme = $(this).attr('data-theme')
	// 如果是dark表示现在是dark主题，点击后即将切换到light主题
	if (theme === 'dark') {
		$(this).attr('data-theme', 'light')
		$('body').addClass('light')
		$(this).text('Dark')
		window.localStorage.setItem('theme', 'light')
		var str = window.localStorage.getItem('themeContent') || ''
		if (str) {
			$('head').append('<style id="light">' + str + '</style>')
		} else {
			$.ajax({
				type: 'get',
				url: '/getTheme',
				success: function (res) {
					str = res
					$('head').append('<style id="light">' + str + '</style>')
					window.localStorage.setItem('themeContent', str)
				}
			})
		}
	}

	// 如果是light表示现在是light主题，即将变成dark主题
	if (theme === 'light') {
		$('body').removeClass('light')
		$(this).attr('data-theme','dark')
		$(this).text('Light')
		window.localStorage.setItem('theme', 'dark')
	}
})