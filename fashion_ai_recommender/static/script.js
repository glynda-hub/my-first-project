const video = document.getElementById('video');

navigator.mediaDevices.getUserMedia({ video: true })
.then(stream => {
    video.srcObject = stream;
})
.catch(err => {
    alert("Kamera ishlamadi!");
});

function capture() {
    const canvas = document.getElementById('canvas');
    const ctx = canvas.getContext('2d');

    canvas.width = 640;
    canvas.height = 480;

    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

    const imageData = canvas.toDataURL('image/jpeg');

    const height = document.getElementById('height').value;
    const weight = document.getElementById('weight').value;

    fetch('/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            image: imageData,
            height: height,
            weight: weight
        })
    })
    .then(res => res.json())
    .then(data => {

        document.getElementById('face').innerText = "Yuz: " + data.face;
        document.getElementById('style').innerText = "Style: " + data.style;

        const box = document.getElementById('images');
        box.innerHTML = "";

        if (data.images.length === 0) {
            box.innerHTML = "<p>❌ Rasmlar topilmadi</p>";
            return;
        }

        data.images.forEach(src => {
            const img = document.createElement('img');
            img.src = src;
            img.width = 150;
            img.style.margin = "5px";
            box.appendChild(img);
        });

    });
}