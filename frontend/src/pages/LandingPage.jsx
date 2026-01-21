import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, BookOpen, Brain, Share2, Shield, Layers } from 'lucide-react';

const LandingPage = () => {
    const navigate = useNavigate();

    const handleGetStarted = () => {
        navigate('/dashboard');
    };

    return (
        <div className="min-h-screen bg-white text-slate-900 font-sans selection:bg-blue-100">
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
                <section className="max-w-5xl mx-auto px-6 text-center py-20 md:py-32">
                    <h1 className="text-4xl md:text-6xl font-bold tracking-tight text-slate-900 mb-6 leading-[1.1]">
                        An AI Notebook That Thinks <br className="hidden md:block" /> With Your Research Papers
                    </h1>
                    <p className="text-lg md:text-xl text-slate-500 max-w-2xl mx-auto mb-10 leading-relaxed">
                        Upload papers, ask questions, explore mind maps, and build knowledge — all inside a persistent research notebook.
                    </p>

                    <div className="flex flex-col sm:flex-row items-center justify-center gap-4 mb-20">
                        <button
                            onClick={handleGetStarted}
                            className="px-8 py-3.5 bg-blue-600 text-white text-base font-semibold rounded-full hover:bg-blue-700 transition-all shadow-lg hover:shadow-blue-200 hover:-translate-y-0.5 flex items-center gap-2"
                        >
                            Get Started <ArrowRight size={18} />
                        </button>
                        <button className="px-8 py-3.5 bg-white text-slate-700 border border-slate-200 text-base font-semibold rounded-full hover:bg-slate-50 transition-all hover:border-slate-300">
                            See how it works
                        </button>
                    </div>

                    {/* Visual Mockup */}
                    <div className="relative rounded-2xl border border-slate-200 bg-slate-50/50 p-4 shadow-xl shadow-slate-200/50 max-w-4xl mx-auto overflow-hidden">
                        <div className="aspect-[16/9] bg-white rounded-xl border border-slate-200 flex overflow-hidden">
                            {/* Mock UI: Sidebar */}
                            <div className="w-1/4 border-r border-slate-100 bg-slate-50 p-4 space-y-3 hidden sm:block">
                                <div className="h-4 w-24 bg-slate-200 rounded animate-pulse"></div>
                                <div className="h-8 w-full bg-white border border-slate-200 rounded-lg shadow-sm"></div>
                                <div className="space-y-2 mt-4">
                                    <div className="h-10 w-full bg-white border border-slate-200 rounded-lg"></div>
                                    <div className="h-10 w-full bg-white border border-slate-200 rounded-lg"></div>
                                </div>
                            </div>
                            {/* Mock UI: Chat */}
                            <div className="flex-1 p-6 space-y-6">
                                <div className="flex gap-4">
                                    <div className="w-10 h-10 rounded-full bg-blue-100 shrink-0"></div>
                                    <div className="flex-1 space-y-2">
                                        <div className="h-4 w-3/4 bg-slate-100 rounded"></div>
                                        <div className="h-4 w-1/2 bg-slate-100 rounded"></div>
                                    </div>
                                </div>
                                <div className="flex gap-4 flex-row-reverse">
                                    <div className="w-10 h-10 rounded-full bg-slate-200 shrink-0"></div>
                                    <div className="p-3 bg-slate-100 rounded-2xl rounded-tr-none text-xs text-slate-400">
                                        Explain the methodology...
                                    </div>
                                </div>
                            </div>
                        </div>
                        {/* Mind Map overlay hint */}
                        <div className="absolute bottom-8 right-8 bg-white p-4 rounded-xl shadow-lg border border-slate-200 hidden md:flex items-center gap-3">
                            <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center text-green-600">
                                <Brain size={20} />
                            </div>
                            <div>
                                <div className="text-xs font-bold text-slate-800">Mind Map Generated</div>
                                <div className="text-[10px] text-slate-500">Visualizing concepts...</div>
                            </div>
                        </div>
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
                                <div key={i} className="bg-white p-8 rounded-2xl border border-slate-200 hover:shadow-md transition-shadow">
                                    <div className="w-12 h-12 bg-blue-50 text-blue-600 rounded-xl flex items-center justify-center mb-6">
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
                <section id="how-it-works" className="py-24 max-w-5xl mx-auto px-6">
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
                                <div key={i} className="flex gap-8 items-start relative">
                                    <div className="w-14 h-14 bg-white border-2 border-slate-100 rounded-full flex items-center justify-center shrink-0 z-10 text-slate-900 font-bold shadow-sm">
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
                <section id="features" className="py-24 bg-slate-900 text-white">
                    <div className="max-w-7xl mx-auto px-6">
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
                                <div key={i} className="flex items-center gap-3 p-4 rounded-lg bg-white/5 border border-white/10">
                                    <div className="w-2 h-2 rounded-full bg-blue-400"></div>
                                    <span className="text-sm font-medium text-slate-200">{f}</span>
                                </div>
                            ))}
                        </div>
                    </div>
                </section>

                {/* 7. TRUST & ETHICS */}
                <section id="ethics" className="py-24 max-w-4xl mx-auto px-6 text-center">
                    <div className="inline-flex items-center justify-center p-3 bg-green-50 text-green-700 rounded-full mb-8">
                        <Shield size={24} />
                    </div>
                    <h2 className="text-3xl font-bold text-slate-900 mb-6">Grounded. Transparent. Research-First.</h2>
                    <p className="text-lg text-slate-600 mb-10 leading-relaxed max-w-2xl mx-auto">
                        We believe AI tools for research must be trustworthy. That's why Vertical.ai never trains on your data and always cites its sources.
                    </p>
                    <div className="flex flex-wrap justify-center gap-4">
                        {["Answers based only on your docs", "Clear citations for every response", "No hallucinated sources", "Designed for academic use"].map((t, i) => (
                            <span key={i} className="px-4 py-2 bg-slate-100 text-slate-700 text-sm font-medium rounded-full">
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
