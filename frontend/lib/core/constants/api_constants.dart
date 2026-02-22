class ApiConstants {
  static const String baseUrl = 'http://localhost:8000/api/v1';
  
  static const String login = '/auth/login';
  static const String register = '/auth/register';
  static const String profile = '/auth/me';
  
  static const String analyzePhoto = '/food/analyze-photo';
  static const String barcodeLookup = '/food/barcode/';
  static const String foodSearch = '/food/search';
  static const String foodCreate = '/food/';
  
  static const String logMeal = '/meals/log';
  static const String todayMeals = '/meals/today';
  static const String dailyReport = '/reports/daily';
  static const String weeklyReport = '/reports/weekly';
  static const String monthlyReport = '/reports/monthly';
  
  static const String chatSend = '/chat/send';
  
  static const String quickLogMeal = '/meals/quick-log';
}
