// Handle file upload
document.getElementById('upload-form').addEventListener('submit', function(e){
    e.preventDefault();
    const fileInput = document.getElementById('dog_image');
    if(!fileInput.files.length) return alert('Please select an image');

    const formData = new FormData();
    formData.append('dog_image', fileInput.files[0]);

    fetch('/', { method:'POST', body: formData })
    .then(res => res.text())
    .then(html => {
        document.open();
        document.write(html);
        document.close();
    })
    .catch(err => alert('Prediction error'));
});

// Live camera setup
const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const captureBtn = document.getElementById('capture-btn');

navigator.mediaDevices.getUserMedia({ video: true })
.then(stream => {
    video.srcObject = stream;
    video.play(); // explicitly start video
})
.catch(err => console.error('Camera not allowed or not found', err));


// Capture frame and predict
captureBtn.addEventListener('click', () => {
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0, 224, 224);
    canvas.toBlob(blob => {
        const formData = new FormData();
        formData.append('dog_image', blob, 'capture.jpg');

        fetch('/predict', { method:'POST', body: formData })
        .then(res => res.json())
        .then(data => {
            if(data.error) return alert(data.error);
            document.getElementById('live-result').style.display = 'block';
            document.getElementById('live-breed').textContent = data.breed;
            document.getElementById('live-img').src = '/uploads/' + data.filename;
        })
        .catch(err => alert('Prediction error'));
    }, 'image/jpeg');
});

// Clear functions
function clearUpload() {
    document.getElementById('result').style.display = 'none';
}

function clearLive() {
    document.getElementById('live-result').style.display = 'none';
    document.getElementById('live-img').src = '';
    document.getElementById('live-breed').textContent = '';
}
