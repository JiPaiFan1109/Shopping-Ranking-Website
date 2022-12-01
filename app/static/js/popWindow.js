function displayWindow () {
	/*To suspend the display of the window,  turn display into a block*/
	document.getElementById("window").style.display = "block";
	/*Darken the background*/
	document.getElementById("shadow").style.display = "block";
}

/*When invoked by clicking this method, the hover window and background are all hidden*/
function hideWindow () {
	document.getElementById("window").style.display = "none";
	document.getElementById("shadow").style.display = "none";
}

const close = document.getElementById("close-flash")
close.addEventListener('click', function(){
	this.parentElement.style.display = 'none'
})