"use client";

import { useCallback, useRef, useState } from "react";
import { Upload, FileText, X } from "lucide-react";

interface FileUploadProps {
  onFileSelect: (file: File) => void;
  selectedFile: File | null;
  onClear: () => void;
  accept?: string;
}

export default function FileUpload({
  onFileSelect,
  selectedFile,
  onClear,
  accept = ".pdf,.txt",
}: FileUploadProps) {
  const [dragOver, setDragOver] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setDragOver(false);
      const file = e.dataTransfer.files[0];
      if (file) onFileSelect(file);
    },
    [onFileSelect],
  );

  const handleChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0];
      if (file) onFileSelect(file);
    },
    [onFileSelect],
  );

  if (selectedFile) {
    return (
      <div className="flex items-center gap-3 p-4 bg-base-100 border border-base-300 rounded-lg">
        <FileText size={20} className="text-primary" />
        <div className="flex-1">
          <p className="font-medium text-sm">{selectedFile.name}</p>
          <p className="text-xs text-base-content/60">
            {(selectedFile.size / 1024).toFixed(1)} KB
          </p>
        </div>
        <button className="btn btn-ghost btn-sm btn-circle" onClick={onClear}>
          <X size={16} />
        </button>
      </div>
    );
  }

  return (
    <div
      className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
        dragOver ? "border-primary bg-primary/5" : "border-base-300 hover:border-primary/50"
      }`}
      onDragOver={(e) => {
        e.preventDefault();
        setDragOver(true);
      }}
      onDragLeave={() => setDragOver(false)}
      onDrop={handleDrop}
      onClick={() => inputRef.current?.click()}
    >
      <Upload size={32} className="mx-auto mb-3 text-base-content/40" />
      <p className="text-sm font-medium">Drop your file here or click to browse</p>
      <p className="text-xs text-base-content/50 mt-1">PDF or TXT files only</p>
      <input
        ref={inputRef}
        type="file"
        accept={accept}
        onChange={handleChange}
        className="hidden"
      />
    </div>
  );
}
