const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');
const uploadSection = document.getElementById('upload-section');
const processingSection = document.getElementById('processing-section');
const resultSection = document.getElementById('result-section');
const statusText = document.getElementById('status-text');
const progressFill = document.getElementById('progress-fill');

// Lottie Animation
const animation = lottie.loadAnimation({
    container: document.getElementById('lottie-loader'),
    renderer: 'svg',
    loop: true,
    autoplay: true,
    path: 'https://assets5.lottiefiles.com/packages/lf20_usmfx6bp.json' // Gradient loader
});

// Drag & Drop
dropZone.addEventListener('click', () => fileInput.click());
dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('dragover');
});
dropZone.addEventListener('dragleave', () => dropZone.classList.remove('dragover'));
dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('dragover');
    if (e.dataTransfer.files.length) handleUpload(e.dataTransfer.files[0]);
});

fileInput.addEventListener('change', (e) => {
    if (e.target.files.length) handleUpload(e.target.files[0]);
});

async function handleUpload(file) {
    // Show Processing UI
    uploadSection.classList.add('hidden');
    processingSection.classList.remove('hidden');

    const formData = new FormData();
    formData.append('file', file);

    try {
        const res = await fetch('/upload', { method: 'POST', body: formData });
        const data = await res.json();

        if (res.ok) {
            pollStatus(data.id);
        } else {
            alert('Upload failed: ' + data.error);
            resetUI();
        }
    } catch (e) {
        alert('Error: ' + e.message);
        resetUI();
    }
}

async function pollStatus(fileId) {
    let progress = 0;

    // Fake progress for visual feedback
    const interval = setInterval(() => {
        if (progress < 90) {
            progress += Math.random() * 5;
            progressFill.style.width = `${Math.min(progress, 90)}%`;
        }
    }, 500);

    const check = async () => {
        try {
            const res = await fetch(`/status/${fileId}`);
            const data = await res.json();

            if (data.status === 'completed') {
                clearInterval(interval);
                progressFill.style.width = '100%';
                statusText.innerText = 'Completed!';

                setTimeout(() => {
                    showResult(data.original_url, data.translated_url);
                }, 800);
            } else {
                setTimeout(check, 2000);
            }
        } catch (e) {
            console.error(e);
        }
    };

    check();
}

function showResult(originalUrl, translatedUrl) {
    processingSection.classList.add('hidden');
    resultSection.classList.remove('hidden');

    document.getElementById('original-img').src = originalUrl;
    document.getElementById('translated-img').src = translatedUrl;
    document.getElementById('download-btn').href = translatedUrl;
}

function resetUI() {
    uploadSection.classList.remove('hidden');
    processingSection.classList.add('hidden');
    resultSection.classList.add('hidden');
    progressFill.style.width = '0%';
}
