import React from 'react';

const AttackBadge = ({ attackType, severity }) => {
  const getColors = () => {
    switch (severity) {
      case 'high':
        return 'bg-red-100 text-red-800 border-red-300';
      case 'medium':
        return 'bg-orange-100 text-orange-800 border-orange-300';
      case 'low':
        return 'bg-yellow-100 text-yellow-800 border-yellow-300';
      default:
        return 'bg-green-100 text-green-800 border-green-300';
    }
  };
  
  const getIcon = () => {
    switch (attackType) {
      case 'DoS':
        return '⚡';
      case 'Exploits':
        return '🎯';
      case 'Reconnaissance':
        return '🔍';
      case 'Fuzzers':
        return '🎲';
      case 'Backdoor':
        return '🚪';
      case 'Analysis':
        return '📊';
      case 'Generic':
        return '⚠️';
      case 'Normal':
        return '✅';
      default:
        return '❓';
    }
  };
  
  return (
    <span className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-medium border ${getColors()}`}>
      <span className="mr-1">{getIcon()}</span>
      {attackType}
    </span>
  );
};

export default AttackBadge;
