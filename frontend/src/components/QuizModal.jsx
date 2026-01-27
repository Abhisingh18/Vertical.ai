import React, { useState } from 'react';
import { X, Trophy, AlertCircle, CheckCircle, HelpCircle, Loader2, ArrowRight } from 'lucide-react';
import { generateQuiz } from '../api';

const QuizModal = ({ isOpen, onClose, notebookId }) => {
    const [status, setStatus] = useState('setup'); // setup, loading, playing, results
    const [difficulty, setDifficulty] = useState('medium');
    const [quizData, setQuizData] = useState(null);
    const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
    const [answers, setAnswers] = useState({}); // { questionId: selectedOption }
    const [showExplanation, setShowExplanation] = useState(false);

    if (!isOpen) return null;

    const handleStart = async () => {
        setStatus('loading');
        try {
            const data = await generateQuiz(notebookId, difficulty);
            setQuizData(data);
            setStatus('playing');
            setCurrentQuestionIndex(0);
            setAnswers({});
            setShowExplanation(false);
        } catch (error) {
            console.error(error);
            setStatus('error');
        }
    };
    
    const handleAnswer = (option) => {
        if (showExplanation) return; // Prevent changing after revealing
        
        const question = quizData.questions[currentQuestionIndex];
        setAnswers(prev => ({ ...prev, [question.id]: option }));
        setShowExplanation(true);
    };
    
    const handleNext = () => {
        if (currentQuestionIndex < quizData.questions.length - 1) {
            setCurrentQuestionIndex(prev => prev + 1);
            setShowExplanation(false);
        } else {
            setStatus('results');
        }
    };
    
    // Calculate Score
    const calculateScore = () => {
        if (!quizData) return 0;
        let correct = 0;
        quizData.questions.forEach(q => {
            if (answers[q.id] === q.correct_answer) correct++;
        });
        return correct;
    };

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
            <div className="bg-white rounded-2xl shadow-2xl w-full max-w-2xl flex flex-col max-h-[90vh] min-h-[400px] animate-in fade-in zoom-in duration-200">
                {/* Header */}
                <div className="p-4 border-b border-slate-100 flex items-center justify-between">
                    <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-full bg-indigo-100 flex items-center justify-center text-indigo-600">
                            <Trophy size={20} fill="currentColor" />
                        </div>
                        <div>
                            <h2 className="text-lg font-bold text-slate-900">Knowledge Quiz</h2>
                            <p className="text-sm text-slate-500">Test your understanding</p>
                        </div>
                    </div>
                    <button onClick={onClose} className="p-2 hover:bg-slate-100 rounded-full text-slate-400 transition-colors">
                        <X size={20} />
                    </button>
                </div>

                {/* Content */}
                <div className="p-6 overflow-y-auto flex-1 flex flex-col">
                    {status === 'setup' && (
                        <div className="flex flex-col items-center justify-center flex-1 text-center space-y-6">
                            <h3 className="text-2xl font-bold text-slate-800">Ready to start?</h3>
                            <p className="text-slate-600 max-w-md">
                                The AI will generate a quiz based strictly on your verified documents. choose your difficulty level below.
                            </p>
                            
                            <div className="flex gap-4">
                                {['easy', 'medium', 'hard'].map(level => (
                                    <button
                                        key={level}
                                        onClick={() => setDifficulty(level)}
                                        className={`px-4 py-2 rounded-lg border-2 font-semibold capitalize transition-all ${
                                            difficulty === level 
                                            ? 'border-indigo-600 bg-indigo-50 text-indigo-700' 
                                            : 'border-slate-200 hover:border-indigo-300 text-slate-600'
                                        }`}
                                    >
                                        {level}
                                    </button>
                                ))}
                            </div>
                            
                            <button 
                                onClick={handleStart}
                                className="px-8 py-3 bg-indigo-600 hover:bg-indigo-700 text-white font-bold rounded-xl shadow-lg shadow-indigo-200 flex items-center gap-2 hover:scale-105 transition-transform"
                            >
                                Generate Quiz <ArrowRight size={20} />
                            </button>
                        </div>
                    )}

                    {status === 'loading' && (
                        <div className="flex flex-col items-center justify-center flex-1 text-gray-500">
                            <Loader2 size={48} className="animate-spin text-indigo-500 mb-4" />
                            <p>Analyzing documents and crafting questions...</p>
                        </div>
                    )}

                    {status === 'playing' && quizData && (
                        <div className="flex flex-col h-full">
                            <div className="flex justify-between text-sm font-medium text-slate-400 mb-4">
                                <span>Question {currentQuestionIndex + 1} of {quizData.questions.length}</span>
                                <span>{difficulty}</span>
                            </div>
                            
                            <h3 className="text-xl font-bold text-slate-800 mb-6 leading-relaxed">
                                {quizData.questions[currentQuestionIndex].question}
                            </h3>
                            
                            <div className="space-y-3 flex-1">
                                {quizData.questions[currentQuestionIndex].options.map((option, idx) => {
                                    const letter = String.fromCharCode(65 + idx); // A, B, C, D
                                    const isSelected = answers[quizData.questions[currentQuestionIndex].id] === letter;
                                    const isCorrect = quizData.questions[currentQuestionIndex].correct_answer === letter;
                                    
                                    let btnClass = "w-full p-4 rounded-xl border-2 text-left flex items-center gap-3 transition-all ";
                                    
                                    if (showExplanation) {
                                        if (isCorrect) btnClass += "border-green-500 bg-green-50 text-green-900";
                                        else if (isSelected) btnClass += "border-red-500 bg-red-50 text-red-900";
                                        else btnClass += "border-slate-100 text-slate-400 opacity-50";
                                    } else {
                                        if (isSelected) btnClass += "border-indigo-600 bg-indigo-50 text-indigo-900";
                                        else btnClass += "border-slate-200 hover:border-indigo-300 hover:bg-slate-50 text-slate-700";
                                    }

                                    return (
                                        <button 
                                            key={idx}
                                            onClick={() => handleAnswer(letter)}
                                            disabled={showExplanation}
                                            className={btnClass}
                                        >
                                            <span className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold border ${
                                                showExplanation && isCorrect ? 'bg-green-200 border-green-300 text-green-800' :
                                                isSelected ? 'bg-indigo-200 border-indigo-300 text-indigo-800' : 
                                                'bg-white border-slate-300 text-slate-500'
                                            }`}>
                                                {letter}
                                            </span>
                                            {option}
                                        </button>
                                    );
                                })}
                            </div>
                            
                            {showExplanation && (
                                <div className="mt-6 p-4 bg-blue-50 border border-blue-100 rounded-xl animate-in fade-in slide-in-from-bottom-2">
                                    <h4 className="font-bold text-blue-900 flex items-center gap-2 mb-1">
                                        <HelpCircle size={16} /> Explanation
                                    </h4>
                                    <p className="text-blue-800 text-sm leading-relaxed">
                                        {quizData.questions[currentQuestionIndex].explanation}
                                    </p>
                                    <div className="mt-4 flex justify-end">
                                        <button 
                                            onClick={handleNext}
                                            className="px-6 py-2 bg-indigo-600 hover:bg-indigo-700 text-white font-bold rounded-lg transition-colors"
                                        >
                                            {currentQuestionIndex < quizData.questions.length - 1 ? "Next Question" : "Finish Quiz"}
                                        </button>
                                    </div>
                                </div>
                            )}
                        </div>
                    )}

                    {status === 'results' && (
                        <div className="text-center flex flex-col items-center justify-center flex-1">
                            <div className="w-24 h-24 rounded-full bg-indigo-100 text-indigo-600 flex items-center justify-center mb-6">
                                <Trophy size={48} fill="currentColor" />
                            </div>
                            <h3 className="text-3xl font-bold text-slate-900 mb-2">Quiz Complete!</h3>
                            <p className="text-slate-500 mb-6">Here is how you performed</p>
                            
                            <div className="text-5xl font-black text-indigo-600 mb-2">
                                {calculateScore()} / {quizData.questions.length}
                            </div>
                            <p className="text-slate-600 font-medium mb-8">Correct Answers</p>
                            
                            <div className="flex gap-4">
                                <button 
                                    onClick={() => setStatus('setup')}
                                    className="px-6 py-2 border border-slate-300 hover:bg-slate-50 text-slate-700 font-bold rounded-lg transition-colors"
                                >
                                    New Quiz
                                </button>
                                <button 
                                    onClick={onClose}
                                    className="px-6 py-2 bg-indigo-600 hover:bg-indigo-700 text-white font-bold rounded-lg transition-colors"
                                >
                                    Close
                                </button>
                            </div>
                        </div>
                    )}
                    
                    {status === 'error' && (
                         <div className="text-center text-red-500">
                             <AlertCircle size={48} className="mx-auto mb-4" />
                             <p>Failed to load quiz. Please try again.</p>
                             <button onClick={() => setStatus('setup')} className="mt-4 underline">Retry</button>
                         </div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default QuizModal;
