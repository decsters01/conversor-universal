/**
 * ProgressBar Component - Reusable progress bar
 */

import React from 'react';

// ProgressBar props
interface ProgressBarProps {
  progress: number;
  showLabel?: boolean;
  size?: 'sm' | 'md' | 'lg';
  variant?: 'default' | 'success' | 'warning' | 'danger';
  animated?: boolean;
  striped?: boolean;
  className?: string;
}

// Size styles
const sizeStyles: Record<string, string> = {
  sm: 'h-1',
  md: 'h-2',
  lg: 'h-4',
};

// Variant styles
const variantStyles: Record<string, string> = {
  default: 'bg-blue-500',
  success: 'bg-green-500',
  warning: 'bg-yellow-500',
  danger: 'bg-red-500',
};

/**
 * ProgressBar component with animations
 */
const ProgressBar: React.FC<ProgressBarProps> = ({
  progress,
  showLabel = false,
  size = 'md',
  variant = 'default',
  animated = true,
  striped = false,
  className = '',
}) => {
  // Clamp progress between 0 and 100
  const clampedProgress = Math.min(100, Math.max(0, progress));

  // Determine variant based on progress if auto
  const getVariant = () => {
    if (variant !== 'default') return variant;
    if (clampedProgress >= 100) return 'success';
    if (clampedProgress >= 75) return 'default';
    if (clampedProgress >= 50) return 'warning';
    return 'danger';
  };

  return (
    <div className={`w-full ${className}`}>
      {/* Label */}
      {showLabel && (
        <div className="flex justify-between items-center mb-1">
          <span className="text-sm font-medium text-slate-300">
            Progresso
          </span>
          <span className="text-sm font-medium text-slate-300">
            {Math.round(clampedProgress)}%
          </span>
        </div>
      )}

      {/* Progress bar container */}
      <div
        className={`
          w-full bg-slate-700 rounded-full overflow-hidden
          ${sizeStyles[size]}
        `}
      >
        {/* Progress bar fill */}
        <div
          className={`
            ${variantStyles[getVariant()]}
            ${animated ? 'transition-all duration-300 ease-out' : ''}
            ${striped ? 'bg-stripes' : ''}
            rounded-full
            ${animated && clampedProgress < 100 ? 'animate-pulse' : ''}
          `}
          style={{ width: `${clampedProgress}%` }}
          role="progressbar"
          aria-valuenow={clampedProgress}
          aria-valuemin={0}
          aria-valuemax={100}
        />
      </div>
    </div>
  );
};

export default ProgressBar;
