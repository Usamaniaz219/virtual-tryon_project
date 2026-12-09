
"use client";

import { X } from "lucide-react";
import React, { useEffect } from "react";
import Image from "next/image";

interface ImageModalProps {
    isOpen: boolean;
    onClose: () => void;
    imageSrc: string | null;
}

const ImageModal: React.FC<ImageModalProps> = ({ isOpen, onClose, imageSrc }) => {
    useEffect(() => {
        if (isOpen) {
            document.body.style.overflow = "hidden";
        } else {
            document.body.style.overflow = "unset";
        }
        return () => {
            document.body.style.overflow = "unset";
        };
    }, [isOpen]);

    if (!isOpen || !imageSrc) return null;

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm" onClick={onClose}>
            <button
                onClick={onClose}
                className="absolute top-4 right-4 text-white hover:text-gray-300 transition-colors bg-white/10 p-2 rounded-full"
            >
                <X className="w-6 h-6" />
            </button>

            <div
                className="relative w-full max-w-5xl h-[80vh] rounded-lg overflow-hidden"
                onClick={(e) => e.stopPropagation()}
            >
                <Image
                    src={imageSrc}
                    alt="Full Preview"
                    fill
                    className="object-contain"
                    quality={100}
                />
            </div>
        </div>
    );
};

export default ImageModal;
