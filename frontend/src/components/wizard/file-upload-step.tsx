"use client";

import FileUpload from "@/components/ui/file-upload";

interface FileUploadStepProps {
  file: File | null;
  onFileSelect: (file: File) => void;
  onClear: () => void;
}

export default function FileUploadStep({ file, onFileSelect, onClear }: FileUploadStepProps) {
  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-xl font-semibold">Upload Q&A File</h2>
        <p className="text-sm text-base-content/60 mt-1">
          Upload a PDF or TXT file containing question-answer pairs. Supported
          formats: &ldquo;Q: ... A: ...&rdquo;, &ldquo;Question: ...
          Answer: ...&rdquo;, or numbered pairs.
        </p>
      </div>
      <FileUpload
        onFileSelect={onFileSelect}
        selectedFile={file}
        onClear={onClear}
      />
    </div>
  );
}
