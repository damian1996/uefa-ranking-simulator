// src/utils/date.js
export const extractMatchday = (dateString) =>
  dateString.split('T')[0];

export const beautifyDate = (dateStr) => {
  const date = new Date(dateStr);
  return `${date.getDate()} ${date.toLocaleString('en-US', {
    month: 'long',
  })} ${date.getFullYear()}`;
};
