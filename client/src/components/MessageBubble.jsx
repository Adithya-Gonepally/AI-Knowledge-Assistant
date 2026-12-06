import { Bot, User, FileText } from "lucide-react";

export default function MessageBubble({ message, sources = [] }) {
  const isUser = message.role === "user";

  return (
    <div className={`flex gap-4 mb-8 ${isUser ? "flex-row-reverse" : ""}`}>
      <div
        className={`w-9 h-9 shrink-0 rounded-xl flex items-center justify-center ${
          isUser ? "bg-indigo-600" : "bg-emerald-600/20"
        }`}
      >
        {isUser ? (
          <User size={18} className="text-white" />
        ) : (
          <Bot size={19} className="text-emerald-400" />
        )}
      </div>

      <div className={`max-w-[78%] ${isUser ? "text-right" : ""}`}>
        <div
          className={`inline-block text-left px-5 py-4 rounded-2xl text-sm leading-7 whitespace-pre-wrap ${
            isUser
              ? "bg-indigo-600 text-white rounded-tr-sm"
              : "bg-[#1B1E29] border border-white/5 text-gray-200 rounded-tl-sm"
          }`}
        >
          {message.content}
        </div>

        {!isUser && sources.length > 0 && (
          <div className="mt-3 text-left">
            <p className="text-xs text-gray-500 mb-2">Sources</p>
            <div className="flex flex-wrap gap-2">
              {sources.map((source, index) => (
                <div
                  key={index}
                  className="bg-[#202431] border border-white/10 rounded-lg px-3 py-2 text-xs text-gray-400"
                >
                  <FileText size={13} className="inline mr-2 text-indigo-400" />
                  {source.filename} · Page {source.page_number ?? "N/A"}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
