import { useRef } from "react";
import { FileText, Upload, Trash2, X, FilePlus2 } from "lucide-react";

export default function DocumentPanel({
  documents = [],
  onUpload,
  onDelete,
  onClose,
  uploading,
}) {
  const fileInput = useRef(null);

  return (
    <div className="w-full md:w-96 h-full bg-[#151822] border-l border-white/10 flex flex-col">
      <div className="h-16 px-5 flex items-center justify-between border-b border-white/10">
        <div>
          <h2 className="font-semibold text-white">Your documents</h2>
          <p className="text-xs text-gray-500">{documents.length} uploaded</p>
        </div>
        <button onClick={onClose} className="text-gray-400 hover:text-white">
          <X size={20} />
        </button>
      </div>

      <div className="p-5">
        <input
          ref={fileInput}
          type="file"
          accept=".pdf,application/pdf"
          className="hidden"
          onChange={(event) => {
            const file = event.target.files?.[0];
            if (file) onUpload(file);
            event.target.value = "";
          }}
        />

        <button
          onClick={() => fileInput.current?.click()}
          disabled={uploading}
          className="w-full border border-dashed border-indigo-500/50 bg-indigo-500/5 hover:bg-indigo-500/10 rounded-xl p-5 flex flex-col items-center gap-2 transition disabled:opacity-50"
        >
          <Upload size={22} className="text-indigo-400" />
          <span className="text-sm text-white">
            {uploading ? "Uploading document..." : "Upload a PDF"}
          </span>
          <span className="text-xs text-gray-500">
            PDF files only · Max 10 MB
          </span>
        </button>
      </div>

      <div className="px-5 pb-2 text-xs uppercase tracking-wider text-gray-500">
        Uploaded files
      </div>

      <div className="flex-1 overflow-y-auto px-4 pb-5 space-y-2">
        {documents.map((document) => (
          <div
            key={document.id}
            className="flex items-center gap-3 p-3 rounded-xl bg-[#1D2230] border border-white/5"
          >
            <div className="w-10 h-10 rounded-lg bg-indigo-500/10 flex items-center justify-center shrink-0">
              <FileText size={19} className="text-indigo-400" />
            </div>

            <div className="min-w-0 flex-1">
              <p className="text-sm text-gray-200 truncate">
                {document.filename}
              </p>
              <p className="text-xs text-gray-500">Document #{document.id}</p>
            </div>

            <button
              onClick={() => onDelete(document.id)}
              title="Delete document"
              className="text-gray-500 hover:text-red-400 p-2"
            >
              <Trash2 size={16} />
            </button>
          </div>
        ))}

        {documents.length === 0 && (
          <div className="text-center py-10 text-gray-500">
            <FilePlus2 size={28} className="mx-auto mb-3 opacity-50" />
            <p className="text-sm">No documents uploaded yet</p>
            <p className="text-xs mt-1">Upload a PDF to get started</p>
          </div>
        )}
      </div>
    </div>
  );
}
