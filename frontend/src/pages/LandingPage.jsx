import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, BookOpen, Brain, Share2, Shield, Layers, PlayCircle, Star } from 'lucide-react';
import HeroAnimation from '../components/HeroAnimation';
import LoginModal from '../components/LoginModal';

const LandingPage = () => {
    const navigate = useNavigate();
    const [isLoginOpen, setIsLoginOpen] = useState(false);

    const handleGetStarted = () => {
        setIsLoginOpen(true);
    };

    const handleLoginSuccess = () => {
        setIsLoginOpen(false);
        navigate('/dashboard');
    };

    return (
        <div className="min-h-screen bg-white text-slate-900 font-sans selection:bg-blue-100">
            {/* Login Modal */}
            <LoginModal
                isOpen={isLoginOpen}
                onClose={() => setIsLoginOpen(false)}
                onLoginSuccess={handleLoginSuccess}
            />

            {/* 2. TOP NAVIGATION BAR */}
            <nav className="fixed top-0 w-full bg-white/80 backdrop-blur-md border-b border-slate-100 z-50">
                <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
                    {/* LEFT */}
                    <div className="flex items-center gap-2">
                        <div className="p-1.5 bg-blue-600 text-white rounded-md">
                            <BookOpen size={20} />
                        </div>
                        <span className="font-bold text-lg tracking-tight text-slate-800">Vertical.ai</span>
                    </div>

                    {/* CENTER - Hidden on mobile, visible on md+ */}
                    <div className="hidden md:flex items-center gap-8 text-sm font-medium text-slate-600">
                        <a href="#how-it-works" className="hover:text-blue-600 transition-colors">How it works</a>
                        <a href="#features" className="hover:text-blue-600 transition-colors">Features</a>
                        <a href="#ethics" className="hover:text-blue-600 transition-colors">Ethics</a>
                        <a href="#" className="hover:text-blue-600 transition-colors">About</a>
                    </div>

                    {/* RIGHT */}
                    <button
                        onClick={handleGetStarted}
                        className="px-5 py-2 bg-slate-900 text-white text-sm font-medium rounded-full hover:bg-slate-800 transition-all shadow-sm hover:shadow-md"
                    >
                        Get Started
                    </button>
                </div>
            </nav>

            <main className="pt-24 pb-20">
                {/* 3. HERO SECTION */}
                <section className="max-w-7xl mx-auto px-6 text-center py-20 md:py-28 relative">
                    {/* Background Decorative Blobs */}
                    <div className="absolute top-0 left-1/4 w-96 h-96 bg-blue-100/50 rounded-full blur-3xl -z-10 animate-pulse"></div>
                    <div className="absolute bottom-0 right-1/4 w-96 h-96 bg-purple-100/50 rounded-full blur-3xl -z-10 animate-pulse delay-700"></div>

                    <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-50 border border-blue-100 text-blue-600 text-xs font-bold mb-8 uppercase tracking-wide">
                        <Star size={12} fill="currentColor" />
                        New: Interactive Mind Maps
                    </div>

                    <h1 className="text-4xl md:text-7xl font-bold tracking-tight text-slate-900 mb-8 leading-[1.1]">
                        Research That <br className="hidden md:block" />
                        <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-indigo-600">Thinks With You</span>
                    </h1>

                    <p className="text-lg md:text-xl text-slate-500 max-w-2xl mx-auto mb-10 leading-relaxed">
                        Upload papers, visualize connections, and get instant answers grounded in your specific sources. The new standard for academic AI.
                    </p>

                    <div className="flex flex-col sm:flex-row items-center justify-center gap-4 mb-20">
                        <button
                            onClick={handleGetStarted}
                            className="px-8 py-4 bg-blue-600 text-white text-base font-semibold rounded-full hover:bg-blue-700 transition-all shadow-xl hover:shadow-blue-200 hover:-translate-y-0.5 flex items-center gap-2"
                        >
                            Start Researching <ArrowRight size={18} />
                        </button>
                        <button
                            onClick={() => document.getElementById('how-it-works').scrollIntoView({ behavior: 'smooth' })}
                            className="px-8 py-4 bg-white text-slate-700 border border-slate-200 text-base font-semibold rounded-full hover:bg-slate-50 transition-all hover:border-slate-300 flex items-center gap-2"
                        >
                            <PlayCircle size={18} /> Watch Demo
                        </button>
                    </div>

                    {/* ANIMATED HERO COMPONENT */}
                    <div className="relative mx-auto max-w-5xl">
                        <HeroAnimation />
                    </div>
                </section>

                {/* 4. VALUE PROPOSITION */}
                <section className="py-20 bg-slate-50 border-y border-slate-200">
                    <div className="max-w-7xl mx-auto px-6">
                        <div className="text-center mb-16">
                            <h2 className="text-3xl font-bold text-slate-900">Built for Researchers, Not Chatbots</h2>
                        </div>

                        <div className="grid md:grid-cols-3 gap-10">
                            {[
                                {
                                    icon: BookOpen,
                                    title: "Document-Centric",
                                    desc: "Your papers stay at the center. AI answers are grounded only in your uploaded documents."
                                },
                                {
                                    icon: Layers,
                                    title: "Persistent Notebooks",
                                    desc: "Chats, notes, and insights are saved together so you can resume your research anytime."
                                },
                                {
                                    icon: Brain,
                                    title: "Structured Understanding",
                                    desc: "Mind maps, tables, and explanations help you see connections — not just summaries."
                                }
                            ].map((item, i) => (
                                <div key={i} className="bg-white p-8 rounded-2xl border border-slate-200 hover:shadow-md transition-shadow group">
                                    <div className="w-12 h-12 bg-blue-50 text-blue-600 rounded-xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
                                        <item.icon size={24} />
                                    </div>
                                    <h3 className="text-xl font-bold text-slate-900 mb-3">{item.title}</h3>
                                    <p className="text-slate-600 leading-relaxed text-sm">{item.desc}</p>
                                </div>
                            ))}
                        </div>
                    </div>
                </section>

                {/* 5. HOW IT WORKS */}
                <section id="how-it-works" className="py-24 max-w-5xl mx-auto px-6 scroll-mt-20">
                    <div className="text-center mb-16">
                        <h2 className="text-3xl font-bold text-slate-900">From Paper to Understanding</h2>
                    </div>

                    <div className="relative">
                        {/* Connector Line */}
                        <div className="absolute left-[28px] top-0 bottom-0 w-0.5 bg-slate-200 hidden md:block"></div>

                        <div className="space-y-12">
                            {[
                                { step: "01", title: "Upload research papers", desc: "Drag and drop PDFs directly into your notebook workspace." },
                                { step: "02", title: "Ask questions in your notebook", desc: "Get citation-backed answers directly from your specific sources." },
                                { step: "03", title: "Explore mind maps and source guides", desc: "Visualize the connections between concepts with one click." },
                                { step: "04", title: "Save, share, and continue later", desc: "Your notebooks are persistent. Come back anytime to continue thinking." }
                            ].map((s, i) => (
                                <div key={i} className="flex gap-8 items-start relative group">
                                    <div className="w-14 h-14 bg-white border-2 border-slate-100 rounded-full flex items-center justify-center shrink-0 z-10 text-slate-900 font-bold shadow-sm group-hover:border-blue-500 group-hover:text-blue-600 transition-colors">
                                        {s.step}
                                    </div>
                                    <div className="pt-2">
                                        <h3 className="text-xl font-bold text-slate-900 mb-2">{s.title}</h3>
                                        <p className="text-slate-600">{s.desc}</p>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>
                </section>

                {/* 6. CORE FEATURES */}
                <section id="features" className="py-24 bg-slate-900 text-white relative overflow-hidden">
                    <div className="absolute top-0 right-0 w-1/3 h-full bg-blue-500/10 blur-3xl"></div>

                    <div className="max-w-7xl mx-auto px-6 relative z-10">
                        <div className="text-center mb-16">
                            <h2 className="text-3xl font-bold text-white">Everything You Need to Work With Research</h2>
                        </div>
                        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
                            {[
                                "AI notebook with permanent memory",
                                "Citation-aware answers",
                                "Interactive, expandable mind maps",
                                "Tables, flashcards, slide outlines",
                                "Shareable research notebooks",
                                "Audio & Video Overviews",
                                "Multi-document synthesis",
                                "Clean, distraction-free UI"
                            ].map((f, i) => (
                                <div key={i} className="flex items-center gap-3 p-4 rounded-lg bg-white/5 border border-white/10 hover:bg-white/10 transition-colors cursor-default">
                                    <div className="w-2 h-2 rounded-full bg-blue-400 shadow-[0_0_10px_rgba(96,165,250,0.5)]"></div>
                                    <span className="text-sm font-medium text-slate-200">{f}</span>
                                </div>
                            ))}
                        </div>
                    </div>
                </section>

                {/* 7. TRUST & ETHICS */}
                <section id="ethics" className="py-24 max-w-4xl mx-auto px-6 text-center">
                    <div className="inline-flex items-center justify-center p-3 bg-green-50 text-green-700 rounded-full mb-8 animate-bounce duration-[3000ms]">
                        <Shield size={24} />
                    </div>
                    <h2 className="text-3xl font-bold text-slate-900 mb-6">Grounded. Transparent. Research-First.</h2>
                    <p className="text-lg text-slate-600 mb-10 leading-relaxed max-w-2xl mx-auto">
                        We believe AI tools for research must be trustworthy. That's why Vertical.ai never trains on your data and always cites its sources.
                    </p>
                    <div className="flex flex-wrap justify-center gap-4">
                        {["Answers based only on your docs", "Clear citations for every response", "No hallucinated sources", "Designed for academic use"].map((t, i) => (
                            <span key={i} className="px-4 py-2 bg-slate-100 text-slate-700 text-sm font-medium rounded-full cursor-default hover:bg-slate-200 transition-colors">
                                {t}
                            </span>
                        ))}
                    </div>
                </section>

                {/* 8. FINAL CTA */}
                <section className="py-24 bg-slate-50 border-t border-slate-200 text-center">
                    <div className="max-w-3xl mx-auto px-6">
                        <h2 className="text-4xl font-bold text-slate-900 mb-8">Start Thinking With Your Papers</h2>
                        <button
                            onClick={handleGetStarted}
                            className="px-10 py-4 bg-blue-600 text-white text-lg font-semibold rounded-full hover:bg-blue-700 transition-all shadow-xl hover:shadow-2xl hover:-translate-y-1"
                        >
                            Get Started
                        </button>
                        <p className="mt-6 text-sm text-slate-400">Free for local research. No credit card required.</p>
                    </div>
                </section>
            </main>

            <footer className="bg-white py-12 border-t border-slate-200">
                <div className="max-w-7xl mx-auto px-6 flex flex-col md:flex-row justify-between items-center gap-6">
                    <div className="flex items-center gap-2">
                        <div className="p-1.5 bg-slate-900 text-white rounded-md">
                            <BookOpen size={16} />
                        </div>
                        <span className="font-bold text-slate-900">Vertical.ai</span>
                    </div>
                    <div className="text-sm text-slate-500">
                        © 2024 Vertical.ai. Inspired by NotebookLM.
                    </div>
                </div>
            </footer>
        </div>
    );
};

export default LandingPage;
