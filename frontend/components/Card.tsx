import React from 'react';

interface CardProps {
    title: string;
    children: React.ReactNode;
    className?: string;
}

const Card: React.FC<CardProps> = ({ title, children, className = '' }) => {
    return (
        <div className={`bg-white/10 backdrop-blur-md border border-white/20 rounded-xl p-6 shadow-xl ${className}`}>
            <h3 className="text-xl font-semibold mb-4 text-white/90">{title}</h3>
            <div className="text-white/80">
                {children}
            </div>
        </div>
    );
};

export default Card;
