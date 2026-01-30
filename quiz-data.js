// Quiz questions database
const quizDatabase = {
    general: [
        {
            question: "What is the capital of France?",
            options: ["London", "Berlin", "Paris", "Madrid"],
            correctAnswer: 2,
            difficulty: "easy"
        },
        {
            question: "Which planet is known as the Red Planet?",
            options: ["Venus", "Mars", "Jupiter", "Saturn"],
            correctAnswer: 1,
            difficulty: "easy"
        },
        {
            question: "Who painted the Mona Lisa?",
            options: ["Vincent van Gogh", "Pablo Picasso", "Leonardo da Vinci", "Michelangelo"],
            correctAnswer: 2,
            difficulty: "easy"
        },
        {
            question: "What is the largest ocean on Earth?",
            options: ["Atlantic Ocean", "Indian Ocean", "Arctic Ocean", "Pacific Ocean"],
            correctAnswer: 3,
            difficulty: "easy"
        },
        {
            question: "How many continents are there?",
            options: ["5", "6", "7", "8"],
            correctAnswer: 2,
            difficulty: "easy"
        }
    ],
    science: [
        {
            question: "What is the chemical symbol for water?",
            options: ["H2O", "CO2", "NaCl", "O2"],
            correctAnswer: 0,
            difficulty: "easy"
        },
        {
            question: "What force keeps us on the ground?",
            options: ["Magnetism", "Gravity", "Friction", "Inertia"],
            correctAnswer: 1,
            difficulty: "easy"
        },
        {
            question: "What is the speed of light?",
            options: ["300,000 km/s", "150,000 km/s", "450,000 km/s", "600,000 km/s"],
            correctAnswer: 0,
            difficulty: "medium"
        },
        {
            question: "Which element has the atomic number 1?",
            options: ["Helium", "Oxygen", "Hydrogen", "Carbon"],
            correctAnswer: 2,
            difficulty: "medium"
        },
        {
            question: "What is the process by which plants make food?",
            options: ["Respiration", "Transpiration", "Photosynthesis", "Digestion"],
            correctAnswer: 2,
            difficulty: "medium"
        }
    ],
    history: [
        {
            question: "In which year did World War II end?",
            options: ["1943", "1944", "1945", "1946"],
            correctAnswer: 2,
            difficulty: "medium"
        },
        {
            question: "Who was the first president of the United States?",
            options: ["Thomas Jefferson", "George Washington", "Abraham Lincoln", "John Adams"],
            correctAnswer: 1,
            difficulty: "easy"
        },
        {
            question: "Which ancient civilization built the pyramids?",
            options: ["Greeks", "Romans", "Egyptians", "Mayans"],
            correctAnswer: 2,
            difficulty: "easy"
        },
        {
            question: "When was the Declaration of Independence signed?",
            options: ["1775", "1776", "1781", "1787"],
            correctAnswer: 1,
            difficulty: "medium"
        },
        {
            question: "Who discovered penicillin?",
            options: ["Marie Curie", "Alexander Fleming", "Albert Einstein", "Louis Pasteur"],
            correctAnswer: 1,
            difficulty: "hard"
        }
    ],
    programming: [
        {
            question: "What does HTML stand for?",
            options: [
                "Hyper Text Markup Language",
                "High Tech Modern Language",
                "Hyper Transfer Markup Language",
                "Home Tool Markup Language"
            ],
            correctAnswer: 0,
            difficulty: "easy"
        },
        {
            question: "Which language is known as the language of the web?",
            options: ["Python", "Java", "JavaScript", "C++"],
            correctAnswer: 2,
            difficulty: "easy"
        },
        {
            question: "What is the output of 2 + '2' in JavaScript?",
            options: ["4", "22", "NaN", "Error"],
            correctAnswer: 1,
            difficulty: "medium"
        },
        {
            question: "Which data structure uses LIFO principle?",
            options: ["Queue", "Array", "Stack", "Linked List"],
            correctAnswer: 2,
            difficulty: "medium"
        },
        {
            question: "What does API stand for?",
            options: [
                "Application Programming Interface",
                "Advanced Programming Interface",
                "Application Process Integration",
                "Automated Programming Interface"
            ],
            correctAnswer: 0,
            difficulty: "hard"
        }
    ]
};

// Additional questions for different difficulty levels
const additionalQuestions = {
    medium: [
        {
            question: "What is the largest mammal in the world?",
            options: ["African Elephant", "Blue Whale", "Giraffe", "Polar Bear"],
            correctAnswer: 1,
            difficulty: "medium"
        },
        {
            question: "Which country has the most natural lakes?",
            options: ["Canada", "Russia", "USA", "China"],
            correctAnswer: 0,
            difficulty: "medium"
        }
    ],
    hard: [
        {
            question: "What is the hardest natural substance on Earth?",
            options: ["Gold", "Iron", "Diamond", "Platinum"],
            correctAnswer: 2,
            difficulty: "hard"
        },
        {
            question: "Who wrote 'Crime and Punishment'?",
            options: ["Leo Tolstoy", "Fyodor Dostoevsky", "Anton Chekhov", "Nikolai Gogol"],
            correctAnswer: 1,
            difficulty: "hard"
        }
    ]
};

// Get filtered questions based on category and difficulty
function getQuizQuestions(category, difficulty, count) {
    let baseQuestions = [...quizDatabase[category]];
    
    // Add additional questions based on difficulty
    if (additionalQuestions[difficulty]) {
        baseQuestions = baseQuestions.concat(additionalQuestions[difficulty]);
    }
    
    // Filter by difficulty
    let filteredQuestions = baseQuestions.filter(q => q.difficulty === difficulty);
    
    // If not enough questions of selected difficulty, mix with easier ones
    if (filteredQuestions.length < count) {
        const allCategoryQuestions = [...quizDatabase[category]];
        filteredQuestions = allCategoryQuestions
            .sort((a, b) => {
                const difficultyOrder = { easy: 0, medium: 1, hard: 2 };
                return difficultyOrder[a.difficulty] - difficultyOrder[b.difficulty];
            })
            .slice(0, count);
    }
    
    // Shuffle questions
    filteredQuestions = filteredQuestions.sort(() => Math.random() - 0.5);
    
    return filteredQuestions.slice(0, count);
}