document.addEventListener('DOMContentLoaded', function() {
    const promptInput = document.getElementById('prompt');
    const styleSelect = document.getElementById('style');
    const moodSelect = document.getElementById('mood');
    const sizeSelect = document.getElementById('size');
    const generateBtn = document.getElementById('generate-btn');
    const btnText = generateBtn.querySelector('.btn-text');
    const loadingSpinner = generateBtn.querySelector('.loading-spinner');
    const resultSection = document.getElementById('result-section');
    const generatedImage = document.getElementById('generated-image');
    const revisedPrompt = document.getElementById('revised-prompt');
    const downloadBtn = document.getElementById('download-btn');
    const regenerateBtn = document.getElementById('regenerate-btn');
    const historyGrid = document.getElementById('history-grid');
    const errorToast = document.getElementById('error-toast');
    const errorMessage = document.getElementById('error-message');
    const closeToast = document.getElementById('close-toast');

    let imageHistory = [];

    const exampleCards = document.querySelectorAll('.example-card');
    exampleCards.forEach(card => {
        card.addEventListener('click', () => {
            promptInput.value = card.dataset.prompt;
            styleSelect.value = card.dataset.style;
            promptInput.scrollIntoView({ behavior: 'smooth', block: 'center' });
            promptInput.focus();
        });
    });

    generateBtn.addEventListener('click', generateImage);

    regenerateBtn.addEventListener('click', () => {
        generateImage();
    });

    closeToast.addEventListener('click', () => {
        errorToast.classList.add('hidden');
    });

    async function generateImage() {
        const prompt = promptInput.value.trim();
        
        if (!prompt) {
            showError('Please enter a description for your image');
            return;
        }

        setLoading(true);

        try {
            const response = await fetch('/generate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    prompt: prompt,
                    style: styleSelect.value,
                    mood: moodSelect.value,
                    size: sizeSelect.value
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Failed to generate image');
            }

            displayResult(data);
            addToHistory(data);

        } catch (error) {
            showError(error.message);
        } finally {
            setLoading(false);
        }
    }

    function setLoading(isLoading) {
        generateBtn.disabled = isLoading;
        if (isLoading) {
            btnText.textContent = 'Generating...';
            loadingSpinner.classList.remove('hidden');
        } else {
            btnText.textContent = 'Generate Art';
            loadingSpinner.classList.add('hidden');
        }
    }

    function displayResult(data) {
        generatedImage.src = data.image_url;
        generatedImage.alt = data.original_prompt;
        revisedPrompt.textContent = data.revised_prompt ? `"${data.revised_prompt}"` : '';
        downloadBtn.href = data.image_url;
        downloadBtn.download = `ai-art-${data.image_id}.png`;
        resultSection.classList.remove('hidden');
        resultSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    function addToHistory(data) {
        imageHistory.unshift(data);
        
        if (imageHistory.length > 12) {
            imageHistory.pop();
        }

        updateHistoryGrid();
    }

    function updateHistoryGrid() {
        if (imageHistory.length === 0) {
            historyGrid.innerHTML = '<p class="empty-history">Your generated images will appear here</p>';
            return;
        }

        historyGrid.innerHTML = imageHistory.map(item => `
            <div class="history-item" data-url="${item.image_url}" title="${item.original_prompt}">
                <img src="${item.image_url}" alt="${item.original_prompt}">
            </div>
        `).join('');

        const historyItems = historyGrid.querySelectorAll('.history-item');
        historyItems.forEach(item => {
            item.addEventListener('click', () => {
                const imageUrl = item.dataset.url;
                generatedImage.src = imageUrl;
                downloadBtn.href = imageUrl;
                resultSection.classList.remove('hidden');
                resultSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
            });
        });
    }

    function showError(message) {
        errorMessage.textContent = message;
        errorToast.classList.remove('hidden');
        
        setTimeout(() => {
            errorToast.classList.add('hidden');
        }, 5000);
    }

    promptInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && e.ctrlKey) {
            generateImage();
        }
    });
});
