import { useEffect, useRef, useState } from "react";
import { Send, Sparkles, Paperclip, FileText, CheckCircle } from "lucide-react";
import MessageBubble from "./MessageBubble";

export default function ChatWindow({
  messages = [],
  sources = {},
  question,
  setQuestion,
  onSend,
  onUpload,
  uploading,
  loading,
  activeConversation,
}) {
  const bottomRef = useRef(null);
  const fileInputRef = useRef(null);

  const [uploadNotice, setUploadNotice] = useState("");

  // Scroll to the latest message.
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  // Clear the previous conversation's upload notification.
  useEffect(() => {
    setUploadNotice("");
  }, [activeConversation]);

  const handleFileChange = async (event) => {
    const file = event.target.files?.[0];

    // Allow selecting the same file again.
    event.target.value = "";

    if (!file) return;

    if (!file.name.toLowerCase().endsWith(".pdf")) {
      setUploadNotice("Please select a PDF file.");
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setUploadNotice("File size must be less than 10 MB.");
      return;
    }

    setUploadNotice("");

    const success = await onUpload(file);

    if (success) {
      setUploadNotice(`${file.name} uploaded successfully.`);
    }
  };

  return (
    <main className="flex-1 min-w-0 h-full flex flex-col bg-[#0D0F15] text-white">
      {/* Header */}
      <header className="h-16 shrink-0 border-b border-white/10 flex items-center justify-between px-8">
        <div>
          <h2 className="font-medium">AI Knowledge Assistant</h2>

          <p className="text-xs text-gray-500">
            Ask questions about your documents
          </p>
        </div>

        <div className="flex items-center gap-2 text-xs text-emerald-400">
          <span className="w-2 h-2 rounded-full bg-emerald-400" />
          AI Assistant
        </div>
      </header>

      {/* Chat Messages */}
      <section className="flex-1 min-h-0 overflow-y-auto px-6 md:px-16 py-10">
        {messages.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-center">
            <div className="w-16 h-16 rounded-2xl bg-indigo-600/20 flex items-center justify-center mb-6">
              <Sparkles size={30} className="text-indigo-400" />
            </div>

            <h1 className="text-3xl font-semibold mb-3">
              Your knowledge, unlocked.
            </h1>

            <p className="text-gray-500 max-w-md leading-7">
              Ask questions about your uploaded PDFs. Get contextual answers
              with relevant document references and page citations.
            </p>

            {!activeConversation && (
              <p className="text-indigo-300 text-sm mt-5">
                Create a new conversation to get started.
              </p>
            )}
          </div>
        ) : (
          messages.map((message) => (
            <MessageBubble
              key={message.id}
              message={message}
              sources={sources[message.id] || []}
            />
          ))
        )}

        {loading && (
          <div className="text-sm text-indigo-300 animate-pulse">
            AI is thinking...
          </div>
        )}

        <div ref={bottomRef} />
      </section>

      {/* Input Area */}
      <footer className="px-6 md:px-16 pb-7 pt-3 shrink-0">
        <form
          onSubmit={(event) => {
            event.preventDefault();
            onSend();
          }}
          className="max-w-4xl mx-auto bg-[#1B1E29] border border-white/10 rounded-2xl p-3 focus-within:border-indigo-500/60 transition"
        >
          <textarea
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter" && !event.shiftKey) {
                event.preventDefault();
                onSend();
              }
            }}
            placeholder="Ask anything about your documents..."
            rows={2}
            className="w-full bg-transparent outline-none resize-none text-sm text-white placeholder:text-gray-600 px-2 py-2"
          />

          {/* Upload Notification */}
          {uploadNotice && (
            <div className="flex items-center gap-2 text-xs text-emerald-400 px-2 py-2">
              <CheckCircle size={14} />
              {uploadNotice}
            </div>
          )}

          <div className="flex items-center justify-between mt-2">
            {/* PDF Upload */}
            <div className="flex items-center gap-3 text-xs text-gray-500">
              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf,application/pdf"
                className="hidden"
                onChange={handleFileChange}
              />

              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                disabled={uploading || !activeConversation}
                title="Upload PDF"
                className="flex items-center gap-2 hover:text-indigo-400 disabled:opacity-40 transition"
              >
                <Paperclip size={16} />

                <span>{uploading ? "Uploading..." : "Attach PDF"}</span>
              </button>

              <span className="hidden sm:flex items-center gap-1">
                <FileText size={13} />
                Answers grounded in your documents
              </span>
            </div>

            {/* Send Message */}
            <button
              type="submit"
              disabled={loading || !question.trim() || !activeConversation}
              className="bg-indigo-600 hover:bg-indigo-500 disabled:opacity-40 disabled:cursor-not-allowed px-4 py-2 rounded-xl flex items-center gap-2 text-sm transition"
            >
              Send <Send size={15} />
            </button>
          </div>
        </form>
      </footer>
    </main>
  );
}
