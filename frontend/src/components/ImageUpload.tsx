"use client";

import { Upload, X, Eye } from "lucide-react";
import React, { useState, useRef } from "react";
import Image from "next/image";
import ImageModal from "./ImageModal";

interface ImageUploadProps {
    label: string;
    onImageSelect: (file: File | null) => void;
    selectedImage: File | null;
}

const ImageUpload: React.FC<ImageUploadProps> = ({ label, onImageSelect, selectedImage }) => {
    const [preview, setPreview] = useState<string | null>(null);
    const [isModalOpen, setIsModalOpen] = useState(false);
    const fileInputRef = useRef<HTMLInputElement>(null);

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0];
        if (file) {
            setPreview(URL.createObjectURL(file));
            onImageSelect(file);
        }
    };

    const clearImage = (e: React.MouseEvent) => {
        e.stopPropagation();
        setPreview(null);
        onImageSelect(null);
        if (fileInputRef.current) {
            fileInputRef.current.value = "";
        }
    };

    const openPreview = (e: React.MouseEvent) => {
        e.stopPropagation();
        setIsModalOpen(true);
    };

    return (
        <div className="flex flex-col gap-2 w-full max-w-sm">
            <span className="text-sm font-medium text-gray-700 dark:text-gray-300">{label}</span>

            {!preview ? (
                <div
                    onClick={() => fileInputRef.current?.click()}
                    className="border-2 border-dashed border-gray-300 dark:border-gray-600 rounded-xl p-8 flex flex-col items-center justify-center cursor-pointer hover:border-blue-500 hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors h-64"
                >
                    <Upload className="w-8 h-8 text-gray-400 mb-2" />
                    <p className="text-sm text-gray-500 text-center">Click to upload image</p>
                    <input
                        type="file"
                        ref={fileInputRef}
                        onChange={handleFileChange}
                        accept="image/*"
                        className="hidden"
                    />
                </div>
            ) : (
                <div className="relative h-64 w-full rounded-xl overflow-hidden border border-gray-200 dark:border-gray-700 group">
                    <Image
                        src={preview}
                        alt="Preview"
                        fill
                        className="object-cover"
                    />

                    <div className="absolute inset-0 bg-black/0 group-hover:bg-black/20 transition-colors flex items-center justify-center gap-2 opacity-0 group-hover:opacity-100">
                        <button
                            onClick={openPreview}
                            className="bg-white/90 hover:bg-white text-gray-800 p-2 rounded-full transition-all transform hover:scale-105 shadow-md"
                            title="View Fullscreen"
                        >
                            <Eye className="w-5 h-5" />
                        </button>
                        <button
                            onClick={clearImage}
                            className="bg-red-500/90 hover:bg-red-600 text-white p-2 rounded-full transition-all transform hover:scale-105 shadow-md"
                            title="Remove Image"
                        >
                            <X className="w-5 h-5" />
                        </button>
                    </div>
                </div>
            )}

            <ImageModal
                isOpen={isModalOpen}
                onClose={() => setIsModalOpen(false)}
                imageSrc={preview}
            />
        </div>
    );
};

export default ImageUpload;
