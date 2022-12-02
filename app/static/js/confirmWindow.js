
/* Display the confirm Window*/
function Test() {
  document.getElementById("confirmwindow").style.display = "inline";
}

/*When invoked by clicking this method, the hover window and background are all hidden*/
function okOnClick(e) {
  document.getElementById("confirmwindow").style.display = "none";
}

function cancelOnClick(e) {
  document.getElementById("confirmwindow").style.display = "none";
}