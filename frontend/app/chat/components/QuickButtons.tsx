"use client";

interface Button {
  label: string;
  action: string;
}

interface QuickButtonsProps {
  buttons: Button[];
  onSelect?: (action: string) => void;
}

export function QuickButtons({ buttons, onSelect }: QuickButtonsProps) {
  return (
    <div className="mt-2 flex flex-wrap gap-2">
      {buttons.map((btn) => (
        <button
          key={btn.action}
          onClick={() => onSelect?.(btn.action)}
          className="rounded-full border border-blue-300 bg-white px-3 py-1.5 text-sm text-blue-600 hover:bg-blue-50 transition-colors"
        >
          {btn.label}
        </button>
      ))}
    </div>
  );
}
