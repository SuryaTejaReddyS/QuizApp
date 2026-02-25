document.addEventListener('DOMContentLoaded', function () {
    const timerDisplay = document.getElementById('timer-display');
    const quizForm = document.getElementById('quiz-form');
    const timeLimitInput = document.getElementById('time-limit');

    if (!timerDisplay || !quizForm || !timeLimitInput) return;

    let timeLeft = parseInt(timeLimitInput.value);

    function updateTimer() {
        const minutes = Math.floor(timeLeft / 60);
        const seconds = timeLeft % 60;
        timerDisplay.innerHTML =
            '<i class="bi bi-stopwatch me-1"></i>' +
            String(minutes).padStart(2, '0') + ':' +
            String(seconds).padStart(2, '0');

        // Warning when 30 seconds left
        if (timeLeft <= 30) {
            timerDisplay.classList.remove('bg-primary');
            timerDisplay.classList.add('warning');
        }

        if (timeLeft <= 0) {
            clearInterval(interval);
            timerDisplay.innerHTML = '<i class="bi bi-stopwatch me-1"></i>00:00';
            quizForm.dataset.autoSubmit = 'true';
            alert('Time is up! Your quiz is being submitted.');
            quizForm.submit();
            return;
        }

        timeLeft--;
    }

    // Show immediately, then update every second
    updateTimer();
    const interval = setInterval(updateTimer, 1000);
});
