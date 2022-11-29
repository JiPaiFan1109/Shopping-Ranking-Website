// 主题新增样式
var theme = window.localStorage.getItem('theme')
var themeContent = window.localStorage.getItem('themeContent')
if (!theme) theme = 'dark'
if (theme === 'light' && themeContent) {
	$('body').addClass('light')
	$("#theme").attr('data-theme', 'light')
	$('#theme img').attr('src', '../static/img/dark.png')
	$('head').append('<style id="light">' + themeContent + '</style>')
}

$('#theme').click(function () {
	var theme = $(this).attr('data-theme')
	// 如果是dark表示现在是dark主题，点击后即将切换到light主题
	if (theme === 'dark') {
		$(this).attr('data-theme', 'light')
		$('body').addClass('light')
		$(this).find('img').attr('src', '../static/img/dark.png')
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
		$(this).find('img').attr('src', '../static/img/light.png')
		window.localStorage.setItem('theme', 'dark')
		window.localStorage.removeItem('themeContent')
	}
})