import { cn } from "@/lib/utils";

interface Props {
  value: number | null;
  className?: string;
}

export function ConfidenceBadge({ value, className }: Props) {
  if (value === null) {
    return (
      <span className={cn("text-xs px-2 py-0.5 rounded bg-gray-100 text-gray-400", className)}>
        —
      </span>
    );
  }

  const pct = Math.round(value * 100);
  let color = "bg-green-100 text-green-800";
  if (value < 0.5) color = "bg-red-100 text-red-800";
  else if (value < 0.85) color = "bg-yellow-100 text-yellow-800";

  return (
    <span className={cn("text-xs px-2 py-0.5 rounded font-medium", color, className)}>
      {pct}%
    </span>
  );
}
