"use client";

import React, { useState } from "react";
import ImageUpload from "../components/ImageUpload";
import ImageModal from "../components/ImageModal";
import axios from "axios";
import { Loader2, Sparkles, Shirt, Eye } from "lucide-react";
import Image from "next/image";

// The request asks for a blob, so error bodies arrive as a Blob too:
// read it as text and pull out the backend's {"error": "..."} message.
async function readErrorMessage(err: unknown): Promise<string | null> {
  if (!axios.isAxiosError(err)) return null;
  const data: unknown = err.response?.data;
  try {
    const text = data instanceof Blob ? await data.text() : typeof data === "string" ? data : null;
    if (!text) return null;
    const body = JSON.parse(text);
    // Only show plain-text messages: FastAPI validation errors put a list in `detail`.
    const message = body?.error ?? body?.detail;
    return typeof message === "string" ? message : null;
  } catch {
    return null;
  }
}

export default function Home() {
  const [personImage, setPersonImage] = useState<File | null>(null);
  const [clothImage, setClothImage] = useState<File | null>(null);
  const [prompt, setPrompt] = useState("shirt");
  const [generatedImage, setGeneratedImage] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isResultModalOpen, setIsResultModalOpen] = useState(false);

  const handleGenerate = async () => {
    if (!personImage || !clothImage) return;

    setLoading(true);
    setError(null);
    setGeneratedImage(null);

    const formData = new FormData();
    formData.append("image1", personImage); // Person matches Node 1 (Input 1) which was confirmed as Person in previous test
    formData.append("image2", clothImage);  // Cloth matches Node 2 (Input 2)
    formData.append("prompt", prompt);     // Default prompt
    formData.append("threshold", "0.3");

    try {
      // Connect to backend (Port 8000)
      const response = await axios.post("http://localhost:8000/generate", formData, {
        responseType: "blob",
        timeout: 300000, // 5 minutes timeout for queue+execution
      });

      const url = URL.createObjectURL(response.data);
      setGeneratedImage(url);
    } catch (err: unknown) {
      console.error(err);
      setError(
        (await readErrorMessage(err)) ??
          "Failed to generate image. Ensure ComfyUI backend is running."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 text-gray-900 dark:text-gray-100 font-sans">
      <header className="py-6 border-b border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-950">
        <div className="container mx-auto px-4 flex items-center gap-2">
          <div className="bg-blue-600 p-2 rounded-lg">
            <Sparkles className="text-white w-5 h-5" />
          </div>
          <h1 className="text-xl font-bold tracking-tight">Virtual Try-On AI</h1>
        </div>
      </header>

      <main className="container mx-auto px-4 py-8">
        <div className="max-w-5xl mx-auto grid grid-cols-1 lg:grid-cols-2 gap-12">

          {/* Input Section */}
          <div className="space-y-8">
            <div className="space-y-4">
              <h2 className="text-2xl font-semibold">1. Upload Images</h2>
              <p className="text-gray-500 dark:text-gray-400">Select a photo of a person and a clothing item to try on.</p>
            </div>

            <div className="grid grid-cols-1 gap-6">
              <ImageUpload
                label="Person Image"
                selectedImage={personImage}
                onImageSelect={setPersonImage}
              />
              <ImageUpload
                label="Clothing Item"
                selectedImage={clothImage}
                onImageSelect={setClothImage}
              />
            </div>

            <div className="space-y-2">
              <label htmlFor="prompt" className="text-sm font-medium text-gray-700 dark:text-gray-300">
                Segmentation Prompt
              </label>
              <input
                id="prompt"
                type="text"
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                placeholder="e.g. shirt, pant, dress"
                className="w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none transition-all"
              />
              <p className="text-xs text-gray-500">Describe the item to replace (default: &quot;shirt&quot;)</p>
            </div>

            <button
              onClick={handleGenerate}
              disabled={!personImage || !clothImage || loading}
              className={`w-full py-4 rounded-xl text-lg font-medium flex items-center justify-center gap-2 transition-all shadow-lg
                ${!personImage || !clothImage || loading
                  ? "bg-gray-300 dark:bg-gray-800 text-gray-500 cursor-not-allowed"
                  : "bg-blue-600 hover:bg-blue-700 text-white shadow-blue-500/25 hover:shadow-blue-500/40"
                }`}
            >
              {loading ? (
                <>
                  <Loader2 className="animate-spin w-5 h-5" />
                  Generating Try-On...
                </>
              ) : (
                <>
                  <Sparkles className="w-5 h-5" />
                  Generate Try-On
                </>
              )}
            </button>

            {error && (
              <div className="p-4 bg-red-50 dark:bg-red-900/30 text-red-600 dark:text-red-400 rounded-lg border border-red-200 dark:border-red-800 text-sm">
                Error: {error}
              </div>
            )}
          </div>

          {/* Result Section */}
          <div className="space-y-8">
            <div className="space-y-4">
              <h2 className="text-2xl font-semibold">2. Result</h2>
              <p className="text-gray-500 dark:text-gray-400">Your AI-generated try-on result will appear here.</p>
            </div>

            <div className="h-[600px] w-full rounded-2xl bg-white dark:bg-gray-800 border-2 border-dashed border-gray-200 dark:border-gray-700 flex items-center justify-center overflow-hidden relative shadow-sm group">
              {loading ? (
                <div className="text-center space-y-4 animate-pulse">
                  <div className="w-16 h-16 bg-blue-100 dark:bg-blue-900/30 rounded-full flex items-center justify-center mx-auto text-blue-600">
                    <Loader2 className="w-8 h-8 animate-spin" />
                  </div>
                  <p className="text-gray-400 font-medium">Processing... please wait (can take ~30s)</p>
                </div>
              ) : generatedImage ? (
                <div className="relative w-full h-full">
                  <Image
                    src={generatedImage}
                    alt="Generated Result"
                    fill
                    className="object-contain" // Contain to show full result without cropping
                  />

                  {/* Action Overlay */}
                  <div className="absolute inset-0 bg-black/0 group-hover:bg-black/10 transition-colors pointer-events-none" />

                  <div className="absolute bottom-6 left-0 right-0 flex justify-center gap-4 opacity-0 group-hover:opacity-100 transition-opacity">
                    <button
                      onClick={() => setIsResultModalOpen(true)}
                      className="bg-white hover:bg-gray-50 text-gray-900 px-6 py-3 rounded-full font-medium shadow-lg hover:scale-105 transition-transform flex items-center gap-2"
                    >
                      <Eye className="w-4 h-4" />
                      Preview
                    </button>
                    <a
                      href={generatedImage}
                      download="virtual-tryon-result.png"
                      className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-full font-medium shadow-lg hover:scale-105 transition-transform flex items-center gap-2"
                    >
                      Download
                    </a>
                  </div>
                </div>
              ) : (
                <div className="text-center text-gray-400">
                  <Shirt className="w-12 h-12 mx-auto mb-3 opacity-20" />
                  <p>No result generated yet</p>
                </div>
              )}
            </div>
          </div>

        </div>

        <ImageModal
          isOpen={isResultModalOpen}
          onClose={() => setIsResultModalOpen(false)}
          imageSrc={generatedImage}
        />
      </main>
    </div>
  );
}
