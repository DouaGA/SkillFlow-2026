export interface IActivity {
  id: number;
  action: string;
  details: string;
  date: string;
  user: string;
  color: string;
}

export interface IRecentActivitiesProps {
  activities?: IActivity[];
}
