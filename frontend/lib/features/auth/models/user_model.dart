class UserModel {
  final String id;
  final String email;
  final String fullName;
  final int? age;
  final double? height;
  final double? weight;
  final String? gender;
  final String? activityLevel;
  final List<String> dietaryRestrictions;

  UserModel({
    required this.id,
    required this.email,
    required this.fullName,
    this.age,
    this.height,
    this.weight,
    this.gender,
    this.activityLevel,
    this.dietaryRestrictions = const [],
  });

  UserModel copyWith({
    String? id,
    String? email,
    String? fullName,
    int? age,
    double? height,
    double? weight,
    String? gender,
    String? activityLevel,
    List<String>? dietaryRestrictions,
  }) {
    return UserModel(
      id: id ?? this.id,
      email: email ?? this.email,
      fullName: fullName ?? this.fullName,
      age: age ?? this.age,
      height: height ?? this.height,
      weight: weight ?? this.weight,
      gender: gender ?? this.gender,
      activityLevel: activityLevel ?? this.activityLevel,
      dietaryRestrictions: dietaryRestrictions ?? this.dietaryRestrictions,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'email': email,
      'fullName': fullName,
      'age': age,
      'height': height,
      'weight': weight,
      'gender': gender,
      'activityLevel': activityLevel,
      'dietaryRestrictions': dietaryRestrictions,
    };
  }

  factory UserModel.fromJson(Map<String, dynamic> json) {
    return UserModel(
      id: json['id'],
      email: json['email'],
      fullName: json['fullName'],
      age: json['age'],
      height: (json['height'] as num?)?.toDouble(),
      weight: (json['weight'] as num?)?.toDouble(),
      gender: json['gender'],
      activityLevel: json['activityLevel'],
      dietaryRestrictions: List<String>.from(json['dietaryRestrictions'] ?? []),
    );
  }
}
