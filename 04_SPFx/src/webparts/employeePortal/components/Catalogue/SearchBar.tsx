import * as React from 'react';
import { useState, useEffect } from 'react';
import { ISearchBarProps } from './ISearchBarProps';
import styles from './SearchBar.module.scss';

export default function SearchBar({ onSearch, placeholder = 'Rechercher une formation...' }: ISearchBarProps): JSX.Element {
  const [term, setTerm] = useState<string>('');

  useEffect(() => {
    const timer = setTimeout(() => onSearch(term), 300);
    return () => clearTimeout(timer);
  }, [term, onSearch]);

  return (
    <div className={styles.container}>
      <input
        type="text"
        placeholder={placeholder}
        value={term}
        onChange={(e) => setTerm(e.target.value)}
        className={styles.input}
      />
    </div>
  );
}
