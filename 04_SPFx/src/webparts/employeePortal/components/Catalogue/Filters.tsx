import * as React from 'react';
import { IFiltersProps } from './IFiltersProps';
import styles from './Filters.module.scss';

export default function Filters({ label, options, selectedValue, onFilterChange }: IFiltersProps): JSX.Element {
  return (
    <div className={styles.container}>
      <span className={styles.label}>{label} :</span>
      <select
        value={selectedValue}
        onChange={(e) => onFilterChange(e.target.value)}
        className={styles.select}
      >
        {options.map(option => (
          <option key={option} value={option}>{option}</option>
        ))}
      </select>
    </div>
  );
}
