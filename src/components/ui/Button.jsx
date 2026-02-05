import React from "react";

export function Button({ className, children, ...props }) {
  return (
    <button
      className={`bg-blue-500 hover:bg-blue-600 text-white font-medium py-2 px-4 rounded-lg transition ${className}`}
      {...props}
    >
      {children}
    </button>
  );
}
