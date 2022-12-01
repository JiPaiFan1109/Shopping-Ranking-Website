window.onload=function(){
    var dropArea = document.getElementById('drop-area')
    var filesDone = 0
    var filesToDo = 0
    var progressBar = document.getElementById('progress-bar')

    // 阻止默认行为
    ;['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropArea.addEventListener(eventName, preventDefaults, false)
    })

    function preventDefaults (e) {
        e.preventDefault()
        e.stopPropagation()
    }

    // 增加事件，鼠标拖入边框高亮，拖出边框变为原来样子
    ;['dragenter', 'dragover'].forEach(eventName => {
        dropArea.addEventListener(eventName, highlight, false)
    })

    ;['dragleave', 'drop'].forEach(eventName => {
        dropArea.addEventListener(eventName, unhighlight, false)
    })

    function highlight(e) {
        dropArea.classList.add('highlight')
    }

    function unhighlight(e) {
        dropArea.classList.remove('highlight')
    }

    // 增加事件，鼠标放下，之后准备上传图片
    dropArea.addEventListener('drop', handleDrop, false)

    function handleDrop(e) {
        // 从拖拽放下事件中获取拖拽的文件
        let dt = e.dataTransfer
        let files = dt.files

        // 调用图片处理函数，对图片进行处理
        handleFiles(files)
    }

    function previewFile(file) {
        let reader = new FileReader()
        reader.readAsDataURL(file)
        reader.onloadend = function() {
            let img = document.createElement('img')
            img.src = reader.result
            document.getElementById('gallery').appendChild(img)
        }
    }

    // 进度条初始化，fileDone 置 0，filesToDo 置需要上传图片总数
    function initializeProgress(numfiles) {
        progressBar.value = 0
        filesDone = 0
        filesToDo = numfiles
    }

    // 注意，该函作为 fetch 的返回回调函数，意思是每次传输完成一个图片，进度条进行相应变化
    function progressDone() {
        filesDone++
        progressBar.value = filesDone / filesToDo * 100
    }

    function handleFiles(files) {
        files = [...files]
        initializeProgress(files.length)
        files.forEach(uploadFile)
        files.forEach(previewFile)
    }

    function uploadFile(file) {
        // JS 合成表单，利用 POST 方法，实现上传（部署在远端时，要改下下面的 url）
        let url = 'http://127.0.0.1:5000/main/upload'
        let formData = new FormData()

        formData.append('file', file)

        fetch(url, {
            method: 'POST',
            body: formData
        })
            .then(progressDone) // <- Add `progressDone` call here
            .catch(() => { /* Error. Inform the user */ })


        var myimg = URL.createObjectURL(document.getElementById('tp').files[0]);
        var img = new Image();
        img.src = myimg;
        img.onload = function(){
        if(img.width > 425 || img.height > 295){
        alert("You can only upload pictures that are 418x282!");
        $(".remove").click();
        }
        };
    }
}