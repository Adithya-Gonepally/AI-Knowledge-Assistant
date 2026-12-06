import { useState } from "react";
import { BookOpen, Sparkles } from "lucide-react";

export default function Login({ onLogin, onRegister, loading, error }) {
  const [mode, setMode] = useState("login");
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const submit = (event) => {
    event.preventDefault();

    if (mode === "login") {
      onLogin(email, password);
    } else {
      onRegister(username, email, password);
    }
  };

  return (
    <div className="min-h-screen bg-[#0D0F15] text-white flex">
      <div className="hidden lg:flex flex-1 flex-col justify-between p-14 bg-gradient-to-br from-indigo-950 via-[#15152B] to-[#0D0F15]">
        <div className="flex items-center gap-3">
          <div className="bg-indigo-600 p-3 rounded-xl">
            <BookOpen size={23} />
          </div>
          <span className="text-xl font-semibold">Knowledge AI</span>
        </div>

        <div className="max-w-xl">
          <Sparkles className="text-indigo-400 mb-6" size={34} />
          <h1 className="text-5xl font-bold leading-tight">
            Turn your documents into knowledge.
          </h1>
          <p className="text-gray-400 text-lg leading-8 mt-6">
            Upload your PDFs, ask questions in natural language, and get answers
            grounded in your own documents.
          </p>
        </div>

        <p className="text-xs text-gray-600">
          AI Knowledge Assistant · Your personal knowledge workspace
        </p>
      </div>

      <div className="w-full lg:w-[480px] flex items-center justify-center p-7">
        <div className="w-full max-w-sm">
          <div className="lg:hidden flex items-center gap-3 mb-10">
            <div className="bg-indigo-600 p-3 rounded-xl">
              <BookOpen size={22} />
            </div>
            <span className="text-xl font-semibold">Knowledge AI</span>
          </div>

          <h2 className="text-3xl font-semibold">
            {mode === "login" ? "Welcome back" : "Create your account"}
          </h2>

          <p className="text-gray-500 text-sm mt-2 mb-8">
            {mode === "login"
              ? "Sign in to continue to your workspace."
              : "Get started with your personal AI workspace."}
          </p>

          <form onSubmit={submit} className="space-y-5">
            {mode === "register" && (
              <div>
                <label className="text-sm text-gray-300">Username</label>
                <input
                  required
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  className="mt-2 w-full bg-[#1B1E29] border border-white/10 rounded-xl px-4 py-3 outline-none focus:border-indigo-500"
                  placeholder="Your username"
                />
              </div>
            )}

            <div>
              <label className="text-sm text-gray-300">Email</label>
              <input
                required
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="mt-2 w-full bg-[#1B1E29] border border-white/10 rounded-xl px-4 py-3 outline-none focus:border-indigo-500"
                placeholder="you@example.com"
              />
            </div>

            <div>
              <label className="text-sm text-gray-300">Password</label>
              <input
                required
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="mt-2 w-full bg-[#1B1E29] border border-white/10 rounded-xl px-4 py-3 outline-none focus:border-indigo-500"
                placeholder="Enter your password"
              />
            </div>

            {error && <p className="text-sm text-red-400">{error}</p>}

            <button
              disabled={loading}
              className="w-full bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 rounded-xl py-3 font-medium transition"
            >
              {loading
                ? "Please wait..."
                : mode === "login"
                  ? "Sign in"
                  : "Create account"}
            </button>
          </form>

          <p className="text-sm text-gray-500 text-center mt-7">
            {mode === "login"
              ? "Don't have an account?"
              : "Already have an account?"}

            <button
              type="button"
              onClick={() => {
                setMode(mode === "login" ? "register" : "login");
                setError("");
              }}
              className="text-indigo-400 hover:text-indigo-300 ml-2"
            >
              {mode === "login" ? "Register" : "Sign in"}
            </button>
          </p>
        </div>
      </div>
    </div>
  );
}
