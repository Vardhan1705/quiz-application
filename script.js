// Quiz State Management
class QuizManager {
    constructor() {
        this.questions = [];
        this.currentQuestionIndex = 0;
        this.userAnswers = [];
        this.timePerQuestion = [];
        this.questionStartTime = 0;
        this.timerInterval = null;
        this.timeLimit = 30; // seconds per question
        this.timeLeft = this.timeLimit;
        
        this.init();
    }
    
    init() {
        this.setupEventListeners();
        this.updateQuestionCountDisplay();
    }
    
    setupEventListeners() {
        // Start quiz button
        document.getElementById('start-quiz-btn').addEventListener('click', () => {
            this.startQuiz();
        });
        
        // Difficulty buttons
        document.querySelectorAll('.difficulty-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                document.querySelectorAll('.difficulty-btn').forEach(b => b.classList.remove('active'));
                e.target.classList.add('active');
                document.getElementById('difficulty').value = e.target.dataset.level;
            });
        });
        
        // Question count slider
        const questionSlider = document.getElementById('question-count');
        questionSlider.addEventListener('input', () => {
            this.updateQuestionCountDisplay();
        });
        
        // Option selection
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('option-btn') && !e.target.classList.contains('selected')) {
                this.selectAnswer(e.target);
            }
        });
        
        // Navigation buttons
        document.getElementById('prev-btn').addEventListener('click', () => {
            this.previousQuestion();
        });
        
        document.getElementById('next-btn').addEventListener('click', () => {
            this.nextQuestion();
        });
        
        document.getElementById('submit-quiz-btn').addEventListener('click', () => {
            this.submitQuiz();
        });
        
        // Result screen buttons
        document.getElementById('retake-quiz-btn').addEventListener('click', () => {
            this.retakeQuiz();
        });
        
        document.getElementById('new-quiz-btn').addEventListener('click', () => {
            this.goToWelcomeScreen();
        });
    }
    
    updateQuestionCountDisplay() {
        const count = document.getElementById('question-count').value;
        document.querySelector('.slider-value').textContent = `${count} questions`;
    }
    
    startQuiz() {
        const category = document.getElementById('category').value;
        const difficulty = document.getElementById('difficulty').value;
        const questionCount = parseInt(document.getElementById('question-count').value);
        
        // Get questions
        this.questions = getQuizQuestions(category, difficulty, questionCount);
        
        // Initialize answers array
        this.userAnswers = new Array(this.questions.length).fill(null);
        this.timePerQuestion = new Array(this.questions.length).fill(0);
        
        // Update UI
        document.getElementById('quiz-category').textContent = 
            document.getElementById('category').options[document.getElementById('category').selectedIndex].text;
        
        document.getElementById('quiz-difficulty').textContent = 
            difficulty.charAt(0).toUpperCase() + difficulty.slice(1);
        
        document.getElementById('quiz-difficulty').className = `badge difficulty-${difficulty}`;
        
        document.getElementById('total-questions').textContent = this.questions.length;
        
        // Switch to quiz screen
        this.showScreen('quiz-screen');
        
        // Load first question
        this.loadQuestion(0);
    }
    
    showScreen(screenId) {
        document.querySelectorAll('.screen').forEach(screen => {
            screen.classList.remove('active');
        });
        document.getElementById(screenId).classList.add('active');
    }
    
    loadQuestion(index) {
        if (index < 0 || index >= this.questions.length) return;
        
        // Save time spent on previous question
        if (this.currentQuestionIndex >= 0 && this.questionStartTime > 0) {
            const timeSpent = Math.floor((Date.now() - this.questionStartTime) / 1000);
            this.timePerQuestion[this.currentQuestionIndex] = timeSpent;
        }
        
        this.currentQuestionIndex = index;
        this.questionStartTime = Date.now();
        
        // Reset timer
        this.timeLeft = this.timeLimit;
        this.updateTimerDisplay();
        
        // Clear previous timer
        if (this.timerInterval) {
            clearInterval(this.timerInterval);
        }
        
        // Start new timer
        this.startTimer();
        
        // Update progress
        this.updateProgress();
        
        // Load question data
        const question = this.questions[index];
        document.getElementById('question-text').textContent = `Q${index + 1}: ${question.question}`;
        
        // Load options
        const optionsContainer = document.getElementById('options-container');
        optionsContainer.innerHTML = '';
        
        question.options.forEach((option, optionIndex) => {
            const button = document.createElement('button');
            button.className = 'option-btn';
            if (this.userAnswers[index] === optionIndex) {
                button.classList.add('selected');
            }
            button.textContent = option;
            button.dataset.index = optionIndex;
            optionsContainer.appendChild(button);
        });
        
        // Update navigation buttons
        document.getElementById('prev-btn').disabled = index === 0;
        document.getElementById('next-btn').textContent = 
            index === this.questions.length - 1 ? 'Finish' : `Next <i class="fas fa-arrow-right"></i>`;
        
        // Update current question display
        document.getElementById('current-question').textContent = index + 1;
    }
    
    startTimer() {
        const timerCircle = document.getElementById('timer-circle');
        const radius = 36;
        const circumference = 2 * Math.PI * radius;
        
        timerCircle.style.strokeDasharray = circumference;
        timerCircle.style.strokeDashoffset = circumference;
        
        this.timerInterval = setInterval(() => {
            this.timeLeft--;
            this.updateTimerDisplay();
            
            // Update circle progress
            const progress = this.timeLeft / this.timeLimit;
            const offset = circumference - (progress * circumference);
            timerCircle.style.strokeDashoffset = offset;
            
            // Change color based on time
            if (this.timeLeft <= 10) {
                timerCircle.style.stroke = '#dc3545';
                document.getElementById('timer').style.color = '#dc3545';
            } else if (this.timeLeft <= 20) {
                timerCircle.style.stroke = '#ffc107';
                document.getElementById('timer').style.color = '#ffc107';
            } else {
                timerCircle.style.stroke = '#667eea';
                document.getElementById('timer').style.color = '#333';
            }
            
            if (this.timeLeft <= 0) {
                clearInterval(this.timerInterval);
                this.autoSubmitQuestion();
            }
        }, 1000);
    }
    
    updateTimerDisplay() {
        document.getElementById('timer').textContent = `${this.timeLeft}s`;
    }
    
    updateProgress() {
        const progress = ((this.currentQuestionIndex + 1) / this.questions.length) * 100;
        document.getElementById('progress-fill').style.width = `${progress}%`;
    }
    
    selectAnswer(optionButton) {
        // Deselect all options
        document.querySelectorAll('.option-btn').forEach(btn => {
            btn.classList.remove('selected');
        });
        
        // Select clicked option
        optionButton.classList.add('selected');
        
        // Save answer
        this.userAnswers[this.currentQuestionIndex] = parseInt(optionButton.dataset.index);
    }
    
    autoSubmitQuestion() {
        if (this.userAnswers[this.currentQuestionIndex] === null) {
            this.userAnswers[this.currentQuestionIndex] = -1; // Mark as unanswered
        }
        
        if (this.currentQuestionIndex < this.questions.length - 1) {
            this.nextQuestion();
        } else {
            this.submitQuiz();
        }
    }
    
    previousQuestion() {
        if (this.currentQuestionIndex > 0) {
            this.loadQuestion(this.currentQuestionIndex - 1);
        }
    }
    
    nextQuestion() {
        if (this.userAnswers[this.currentQuestionIndex] === null) {
            this.userAnswers[this.currentQuestionIndex] = -1; // Mark as unanswered
        }
        
        if (this.currentQuestionIndex < this.questions.length - 1) {
            this.loadQuestion(this.currentQuestionIndex + 1);
        } else {
            this.submitQuiz();
        }
    }
    
    submitQuiz() {
        // Stop timer
        if (this.timerInterval) {
            clearInterval(this.timerInterval);
        }
        
        // Calculate final time for current question
        if (this.questionStartTime > 0) {
            const timeSpent = Math.floor((Date.now() - this.questionStartTime) / 1000);
            this.timePerQuestion[this.currentQuestionIndex] = timeSpent;
        }
        
        // Calculate results
        this.showResults();
    }
    
    showResults() {
        let correctCount = 0;
        let totalTime = 0;
        
        // Calculate results
        this.questions.forEach((question, index) => {
            totalTime += this.timePerQuestion[index];
            if (this.userAnswers[index] === question.correctAnswer) {
                correctCount++;
            }
        });
        
        const scorePercentage = Math.round((correctCount / this.questions.length) * 100);
        const incorrectCount = this.questions.length - correctCount;
        
        // Update result display
        document.getElementById('score-percentage').textContent = `${scorePercentage}%`;
        document.getElementById('correct-count').textContent = correctCount;
        document.getElementById('incorrect-count').textContent = incorrectCount;
        document.getElementById('total-time').textContent = `${totalTime}s`;
        
        // Generate charts
        this.generateCharts(correctCount, incorrectCount);
        
        // Generate question analysis
        this.generateQuestionAnalysis();
        
        // Show results screen
        this.showScreen('results-screen');
    }
    
    generateCharts(correctCount, incorrectCount) {
        // Performance Chart (Pie)
        const performanceCtx = document.getElementById('performance-chart').getContext('2d');
        new Chart(performanceCtx, {
            type: 'pie',
            data: {
                labels: ['Correct', 'Incorrect'],
                datasets: [{
                    data: [correctCount, incorrectCount],
                    backgroundColor: ['#4CAF50', '#F44336'],
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
        
        // Time per Question Chart (Bar)
        const timeCtx = document.getElementById('time-chart').getContext('2d');
        new Chart(timeCtx, {
            type: 'bar',
            data: {
                labels: this.questions.map((_, i) => `Q${i + 1}`),
                datasets: [{
                    label: 'Time Spent (seconds)',
                    data: this.timePerQuestion,
                    backgroundColor: this.timePerQuestion.map((time, i) => {
                        return this.userAnswers[i] === this.questions[i].correctAnswer ? '#4CAF50' : '#F44336';
                    }),
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Seconds'
                        }
                    }
                }
            }
        });
    }
    
    generateQuestionAnalysis() {
        const analysisContainer = document.getElementById('question-analysis');
        analysisContainer.innerHTML = '';
        
        this.questions.forEach((question, index) => {
            const userAnswer = this.userAnswers[index];
            const isCorrect = userAnswer === question.correctAnswer;
            const timeSpent = this.timePerQuestion[index];
            
            const analysisItem = document.createElement('div');
            analysisItem.className = `question-analysis-item ${isCorrect ? 'correct' : 'incorrect'}`;
            
            const userAnswerText = userAnswer === -1 ? 'Not answered' : question.options[userAnswer];
            const correctAnswerText = question.options[question.correctAnswer];
            
            analysisItem.innerHTML = `
                <h4>Q${index + 1}: ${question.question}</h4>
                <p><strong>Your Answer:</strong> ${userAnswerText}</p>
                <p><strong>Correct Answer:</strong> ${correctAnswerText}</p>
                <p><strong>Status:</strong> ${isCorrect ? '✓ Correct' : '✗ Incorrect'}</p>
                <div class="time-spent">
                    <i class="fas fa-clock"></i> Time spent: ${timeSpent} seconds
                </div>
            `;
            
            analysisContainer.appendChild(analysisItem);
        });
    }
    
    retakeQuiz() {
        // Reset answers but keep same questions
        this.userAnswers = new Array(this.questions.length).fill(null);
        this.timePerQuestion = new Array(this.questions.length).fill(0);
        this.currentQuestionIndex = 0;
        
        this.showScreen('quiz-screen');
        this.loadQuestion(0);
    }
    
    goToWelcomeScreen() {
        this.showScreen('welcome-screen');
    }
}

// Initialize quiz when page loads
document.addEventListener('DOMContentLoaded', () => {
    new QuizManager();
});