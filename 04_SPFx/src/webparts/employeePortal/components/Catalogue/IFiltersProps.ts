export interface IFiltersProps {
  label: string;
  options: string[];
  selectedValue: string;
  onFilterChange: (value: string) => void;
}
