import 'dart:io';
import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:image_picker/image_picker.dart';
import 'package:camera/camera.dart';
import 'package:http/http.dart' as http;
import 'package:http_parser/http_parser.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/constants/api_constants.dart';
import '../../auth/providers/auth_provider.dart';
import '../../home/providers/home_provider.dart';

class PhotoScanScreen extends ConsumerStatefulWidget {
  const PhotoScanScreen({super.key});

  @override
  ConsumerState<PhotoScanScreen> createState() => _PhotoScanScreenState();
}

class _PhotoScanScreenState extends ConsumerState<PhotoScanScreen> {
  int _activeTab = 0;
  bool _isLoading = false;
  String? _identifiedName;
  List<dynamic> _results = [];
  String? _error;

  final _barcodeController = TextEditingController();
  final _searchController = TextEditingController();
  final ImagePicker _picker = ImagePicker();

  // Camera
  CameraController? _cameraController;
  bool _isCameraInitialized = false;
  bool _isCameraAvailable = false;
  String? _cameraError;

  @override
  void initState() {
    super.initState();
    _initCamera();
  }

  Future<void> _initCamera() async {
    try {
      final cameras = await availableCameras();
      if (cameras.isEmpty) {
        setState(() {
          _isCameraAvailable = false;
          _cameraError = 'No camera found on this device.';
        });
        return;
      }

      // Prefer back camera on mobile, first available otherwise
      CameraDescription selectedCamera = cameras.first;
      for (final cam in cameras) {
        if (cam.lensDirection == CameraLensDirection.back) {
          selectedCamera = cam;
          break;
        }
      }

      _cameraController = CameraController(
        selectedCamera,
        ResolutionPreset.high,
        enableAudio: false,
      );

      await _cameraController!.initialize();
      if (mounted) {
        setState(() {
          _isCameraInitialized = true;
          _isCameraAvailable = true;
        });
      }
    } catch (e) {
      setState(() {
        _isCameraAvailable = false;
        _cameraError = 'Camera not available: ${e.toString()}';
      });
    }
  }

  @override
  void dispose() {
    _cameraController?.dispose();
    _barcodeController.dispose();
    _searchController.dispose();
    super.dispose();
  }

  String? get _token => ref.read(authProvider).token;

  // ── CAPTURE FROM CAMERA ──
  Future<void> _capturePhoto() async {
    if (_cameraController == null || !_cameraController!.value.isInitialized) return;

    try {
      final XFile photo = await _cameraController!.takePicture();
      await _identifyPhoto(File(photo.path));
    } catch (e) {
      setState(() => _error = 'Failed to capture photo: $e');
    }
  }

  // ── PICK FROM GALLERY ──
  Future<void> _pickFromGallery() async {
    final XFile? image = await _picker.pickImage(
      source: ImageSource.gallery,
      maxWidth: 1024,
      maxHeight: 1024,
      imageQuality: 85,
    );
    if (image == null) return;
    await _identifyPhoto(File(image.path));
  }

  // ── IDENTIFY PHOTO ──
  Future<void> _identifyPhoto(File imageFile) async {
    if (_token == null) return;
    setState(() {
      _isLoading = true;
      _error = null;
      _results = [];
      _identifiedName = null;
    });

    try {
      final request = http.MultipartRequest(
        'POST',
        Uri.parse('${ApiConstants.baseUrl}/food/identify-photo'),
      );
      request.headers['Authorization'] = 'Bearer $_token';
      request.files.add(
        await http.MultipartFile.fromPath(
          'file',
          imageFile.path,
          contentType: MediaType('image', 'jpeg'),
        ),
      );

      final streamedResponse = await request.send();
      final response = await http.Response.fromStream(streamedResponse);

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        setState(() {
          _identifiedName = data['identified_name'];
          _results = data['usda_results'] ?? [];
          _isLoading = false;
        });
      } else {
        setState(() {
          _error = 'Failed to identify food. Please try again.';
          _isLoading = false;
        });
      }
    } catch (e) {
      setState(() {
        _error = e.toString();
        _isLoading = false;
      });
    }
  }

  // ── BARCODE ──
  Future<void> _lookupBarcode() async {
    final code = _barcodeController.text.trim();
    if (code.isEmpty || _token == null) return;

    setState(() {
      _isLoading = true;
      _error = null;
      _results = [];
      _identifiedName = null;
    });

    try {
      final response = await http.get(
        Uri.parse('${ApiConstants.baseUrl}${ApiConstants.barcodeLookup}$code'),
        headers: {'Authorization': 'Bearer $_token'},
      );

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        setState(() {
          _identifiedName = data['name'];
          _results = [data];
          _isLoading = false;
        });
      } else {
        setState(() {
          _error = 'Product not found for this barcode.';
          _isLoading = false;
        });
      }
    } catch (e) {
      setState(() {
        _error = e.toString();
        _isLoading = false;
      });
    }
  }

  // ── LOG MEAL ──
  void _showMealTypePicker(Map<String, dynamic> foodItem) {
    showModalBottomSheet(
      context: context,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(24)),
      ),
      builder: (ctx) {
        final name = foodItem['name'] ?? 'Unknown';
        final calories = (foodItem['calories'] ?? 0).toDouble().toInt();
        return SafeArea(
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Log "$name"',
                  style: const TextStyle(fontWeight: FontWeight.w900, fontSize: 18),
                ),
                Text(
                  '$calories kcal per serving',
                  style: const TextStyle(color: AppColors.textMuted, fontSize: 13),
                ),
                const SizedBox(height: 20),
                const Text(
                  'What meal is this?',
                  style: TextStyle(fontWeight: FontWeight.w700, fontSize: 14, color: AppColors.textSecondary),
                ),
                const SizedBox(height: 12),
                Row(
                  children: [
                    _mealTypeButton(ctx, foodItem, 'Breakfast', Icons.egg_alt_rounded),
                    const SizedBox(width: 8),
                    _mealTypeButton(ctx, foodItem, 'Lunch', Icons.lunch_dining_rounded),
                    const SizedBox(width: 8),
                    _mealTypeButton(ctx, foodItem, 'Dinner', Icons.dinner_dining_rounded),
                    const SizedBox(width: 8),
                    _mealTypeButton(ctx, foodItem, 'Snack', Icons.cookie_rounded),
                  ],
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  Widget _mealTypeButton(BuildContext ctx, Map<String, dynamic> foodItem, String type, IconData icon) {
    return Expanded(
      child: InkWell(
        onTap: () {
          Navigator.pop(ctx);
          _logMeal(foodItem, type);
        },
        borderRadius: BorderRadius.circular(14),
        child: Container(
          padding: const EdgeInsets.symmetric(vertical: 16),
          decoration: BoxDecoration(
            color: AppColors.primary.withOpacity(0.08),
            borderRadius: BorderRadius.circular(14),
          ),
          child: Column(
            children: [
              Icon(icon, color: AppColors.primary, size: 28),
              const SizedBox(height: 6),
              Text(
                type,
                style: const TextStyle(fontSize: 11, fontWeight: FontWeight.w700, color: AppColors.textPrimary),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Future<void> _logMeal(Map<String, dynamic> foodItem, String mealType) async {
    if (_token == null) return;
    setState(() => _isLoading = true);

    try {
      final body = {
        'food': {
          'name': foodItem['name'] ?? 'Unknown',
          'brand': foodItem['brand'],
          'calories': (foodItem['calories'] ?? 0).toDouble(),
          'protein': (foodItem['protein'] ?? 0).toDouble(),
          'carbs': (foodItem['carbs'] ?? 0).toDouble(),
          'fats': (foodItem['fats'] ?? 0).toDouble(),
          'fiber': (foodItem['fiber'] ?? 0).toDouble(),
          'sugar': (foodItem['sugar'] ?? 0).toDouble(),
          'serving_size': foodItem['serving_size'] ?? '100g',
          'image_url': foodItem['image_url'],
        },
        'meal_type': mealType,
        'quantity': 1.0,
      };

      final response = await http.post(
        Uri.parse('${ApiConstants.baseUrl}${ApiConstants.quickLogMeal}'),
        headers: {
          'Authorization': 'Bearer $_token',
          'Content-Type': 'application/json',
        },
        body: json.encode(body),
      );

      if (response.statusCode == 200) {
        // Refresh home data
        ref.read(homeProvider.notifier).refresh();

        if (mounted) {
          setState(() {
            _isLoading = false;
            _results = [];
            _identifiedName = null;
          });
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(
              content: Text('✅ ${foodItem['name']} logged as $mealType!'),
              backgroundColor: AppColors.primary,
              behavior: SnackBarBehavior.floating,
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
            ),
          );
        }
      } else {
        setState(() {
          _isLoading = false;
          _error = 'Failed to log meal. Please try again.';
        });
      }
    } catch (e) {
      setState(() {
        _isLoading = false;
        _error = e.toString();
      });
    }
  }

  // ── SEARCH ──
  Future<void> _searchFood() async {
    final query = _searchController.text.trim();
    if (query.isEmpty || _token == null) return;

    setState(() {
      _isLoading = true;
      _error = null;
      _results = [];
      _identifiedName = null;
    });

    try {
      final response = await http.get(
        Uri.parse('${ApiConstants.baseUrl}${ApiConstants.foodSearch}?query=$query'),
        headers: {'Authorization': 'Bearer $_token'},
      );

      if (response.statusCode == 200) {
        final data = json.decode(response.body) as List;
        setState(() {
          _results = data;
          _identifiedName = 'Results for "$query"';
          _isLoading = false;
        });
      } else {
        setState(() {
          _error = 'Search failed. Please try again.';
          _isLoading = false;
        });
      }
    } catch (e) {
      setState(() {
        _error = e.toString();
        _isLoading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: Column(
          children: [
            _buildTopTabs(),
            Expanded(
              child: _isLoading
                  ? _buildLoadingView()
                  : _results.isNotEmpty
                      ? _buildResults()
                      : _buildTabContent(),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildLoadingView() {
    return const Center(
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          CircularProgressIndicator(color: AppColors.primary),
          SizedBox(height: 16),
          Text('🔍 Analyzing your food...', style: TextStyle(color: AppColors.textMuted, fontSize: 15)),
        ],
      ),
    );
  }

  Widget _buildTopTabs() {
    return Container(
      margin: const EdgeInsets.symmetric(horizontal: 24, vertical: 16),
      padding: const EdgeInsets.all(4),
      decoration: BoxDecoration(
        color: const Color(0xFFF1F5F9),
        borderRadius: BorderRadius.circular(12),
      ),
      child: Row(
        children: [
          _buildTabItem('📷 PHOTO', 0),
          _buildTabItem('🔢 BARCODE', 1),
          _buildTabItem('🔍 SEARCH', 2),
        ],
      ),
    );
  }

  Widget _buildTabItem(String label, int index) {
    final isActive = _activeTab == index;
    return Expanded(
      child: GestureDetector(
        onTap: () => setState(() {
          _activeTab = index;
          _results = [];
          _identifiedName = null;
          _error = null;
        }),
        child: Container(
          padding: const EdgeInsets.symmetric(vertical: 12),
          decoration: BoxDecoration(
            color: isActive ? AppColors.primary : Colors.transparent,
            borderRadius: BorderRadius.circular(10),
          ),
          child: Center(
            child: Text(
              label,
              style: TextStyle(
                color: isActive ? Colors.white : AppColors.textMuted,
                fontWeight: FontWeight.w900,
                fontSize: 12,
                letterSpacing: 0.5,
              ),
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildTabContent() {
    switch (_activeTab) {
      case 0:
        return _buildPhotoTab();
      case 1:
        return _buildBarcodeTab();
      case 2:
        return _buildSearchTab();
      default:
        return _buildPhotoTab();
    }
  }

  // ═══════════════ PHOTO TAB ═══════════════
  Widget _buildPhotoTab() {
    return Column(
      children: [
        // Camera preview or fallback
        Expanded(
          child: _isCameraAvailable && _isCameraInitialized
              ? _buildCameraPreview()
              : _buildCameraFallback(),
        ),
        // Controls
        _buildPhotoControls(),
      ],
    );
  }

  Widget _buildCameraPreview() {
    return Stack(
      children: [
        // Full camera preview
        SizedBox.expand(
          child: ClipRRect(
            borderRadius: const BorderRadius.only(
              bottomLeft: Radius.circular(24),
              bottomRight: Radius.circular(24),
            ),
            child: FittedBox(
              fit: BoxFit.cover,
              child: SizedBox(
                width: _cameraController!.value.previewSize?.height ?? 100,
                height: _cameraController!.value.previewSize?.width ?? 100,
                child: CameraPreview(_cameraController!),
              ),
            ),
          ),
        ),
        // Scan overlay corners
        Positioned.fill(
          child: Container(
            decoration: BoxDecoration(
              borderRadius: const BorderRadius.only(
                bottomLeft: Radius.circular(24),
                bottomRight: Radius.circular(24),
              ),
              border: Border.all(color: Colors.white.withOpacity(0.1)),
            ),
          ),
        ),
        // AI badge
        Positioned(
          top: 16,
          left: 0,
          right: 0,
          child: Center(
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
              decoration: BoxDecoration(
                color: Colors.black.withOpacity(0.6),
                borderRadius: BorderRadius.circular(20),
              ),
              child: const Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(Icons.auto_awesome, color: AppColors.primary, size: 16),
                  SizedBox(width: 6),
                  Text(
                    'Point camera at food',
                    style: TextStyle(color: Colors.white, fontSize: 12, fontWeight: FontWeight.w700),
                  ),
                ],
              ),
            ),
          ),
        ),
        // Error display
        if (_error != null)
          Positioned(
            bottom: 16,
            left: 16,
            right: 16,
            child: Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: Colors.red.shade50,
                borderRadius: BorderRadius.circular(12),
              ),
              child: Text(_error!, style: const TextStyle(color: Colors.red, fontSize: 13)),
            ),
          ),
      ],
    );
  }

  Widget _buildCameraFallback() {
    return Column(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        Container(
          width: 120,
          height: 120,
          decoration: BoxDecoration(
            color: AppColors.primary.withOpacity(0.1),
            shape: BoxShape.circle,
          ),
          child: const Icon(Icons.camera_alt_rounded, size: 56, color: AppColors.primary),
        ),
        const SizedBox(height: 24),
        Text(
          _cameraError ?? 'Camera not available',
          textAlign: TextAlign.center,
          style: const TextStyle(color: AppColors.textSecondary, fontSize: 14),
        ),
        const SizedBox(height: 8),
        const Text(
          'Use the gallery button below to pick a food photo',
          textAlign: TextAlign.center,
          style: TextStyle(color: AppColors.textMuted, fontSize: 13),
        ),
        if (_error != null) ...[
          const SizedBox(height: 12),
          Text(_error!, style: const TextStyle(color: Colors.red, fontSize: 13)),
        ],
      ],
    );
  }

  Widget _buildPhotoControls() {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 20),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceEvenly,
        children: [
          // Gallery button
          GestureDetector(
            onTap: _pickFromGallery,
            child: Container(
              width: 56,
              height: 56,
              decoration: BoxDecoration(
                color: const Color(0xFFF1F5F9),
                borderRadius: BorderRadius.circular(16),
              ),
              child: const Icon(Icons.photo_library_rounded, color: AppColors.textMuted, size: 26),
            ),
          ),

          // Capture button (only works if camera is available)
          GestureDetector(
            onTap: _isCameraAvailable ? _capturePhoto : _pickFromGallery,
            child: Container(
              width: 80,
              height: 80,
              padding: const EdgeInsets.all(4),
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                border: Border.all(color: AppColors.primary, width: 4),
              ),
              child: Container(
                decoration: const BoxDecoration(
                  color: AppColors.primary,
                  shape: BoxShape.circle,
                ),
                child: Icon(
                  _isCameraAvailable ? Icons.camera_rounded : Icons.photo_library_rounded,
                  color: Colors.white,
                  size: 32,
                ),
              ),
            ),
          ),

          // Info placeholder
          Container(
            width: 56,
            height: 56,
            decoration: BoxDecoration(
              color: const Color(0xFFF1F5F9),
              borderRadius: BorderRadius.circular(16),
            ),
            child: const Icon(Icons.info_outline_rounded, color: AppColors.textMuted, size: 26),
          ),
        ],
      ),
    );
  }

  // ═══════════════ BARCODE TAB ═══════════════
  Widget _buildBarcodeTab() {
    return Padding(
      padding: const EdgeInsets.all(24),
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Container(
            width: 120,
            height: 120,
            decoration: BoxDecoration(
              color: AppColors.primary.withOpacity(0.1),
              shape: BoxShape.circle,
            ),
            child: const Icon(Icons.qr_code_scanner_rounded, size: 56, color: AppColors.primary),
          ),
          const SizedBox(height: 24),
          const Text(
            'Enter Barcode Number',
            style: TextStyle(fontWeight: FontWeight.w800, fontSize: 20, color: AppColors.textPrimary),
          ),
          const SizedBox(height: 8),
          const Text(
            'Type the barcode number found on your product packaging',
            textAlign: TextAlign.center,
            style: TextStyle(color: AppColors.textSecondary, fontSize: 14),
          ),
          if (_error != null) ...[
            const SizedBox(height: 16),
            Text(_error!, style: const TextStyle(color: Colors.red, fontSize: 13)),
          ],
          const SizedBox(height: 24),
          TextField(
            controller: _barcodeController,
            keyboardType: TextInputType.number,
            decoration: InputDecoration(
              hintText: 'e.g. 7622210449283',
              prefixIcon: const Icon(Icons.qr_code_rounded, color: AppColors.textMuted),
              filled: true,
              fillColor: const Color(0xFFF1F5F9),
              border: OutlineInputBorder(
                borderRadius: BorderRadius.circular(16),
                borderSide: BorderSide.none,
              ),
            ),
            onSubmitted: (_) => _lookupBarcode(),
          ),
          const SizedBox(height: 16),
          SizedBox(
            width: double.infinity,
            height: 50,
            child: ElevatedButton(
              onPressed: _lookupBarcode,
              style: ElevatedButton.styleFrom(
                backgroundColor: AppColors.primary,
                foregroundColor: Colors.white,
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
              ),
              child: const Text('Look Up Product', style: TextStyle(fontWeight: FontWeight.w700)),
            ),
          ),
        ],
      ),
    );
  }

  // ═══════════════ SEARCH TAB ═══════════════
  Widget _buildSearchTab() {
    return Padding(
      padding: const EdgeInsets.all(24),
      child: Column(
        children: [
          const SizedBox(height: 16),
          TextField(
            controller: _searchController,
            decoration: InputDecoration(
              hintText: 'Search food (e.g. banana, chicken breast)',
              prefixIcon: const Icon(Icons.search_rounded, color: AppColors.textMuted),
              filled: true,
              fillColor: const Color(0xFFF1F5F9),
              border: OutlineInputBorder(
                borderRadius: BorderRadius.circular(16),
                borderSide: BorderSide.none,
              ),
            ),
            onSubmitted: (_) => _searchFood(),
          ),
          const SizedBox(height: 12),
          SizedBox(
            width: double.infinity,
            height: 50,
            child: ElevatedButton(
              onPressed: _searchFood,
              style: ElevatedButton.styleFrom(
                backgroundColor: AppColors.primary,
                foregroundColor: Colors.white,
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
              ),
              child: const Text('Search USDA Database', style: TextStyle(fontWeight: FontWeight.w700)),
            ),
          ),
          if (_error != null) ...[
            const SizedBox(height: 16),
            Text(_error!, style: const TextStyle(color: Colors.red, fontSize: 13)),
          ],
          const SizedBox(height: 16),
          const Expanded(
            child: Center(
              child: Text(
                'Search the USDA food database\nfor detailed nutrition information',
                textAlign: TextAlign.center,
                style: TextStyle(color: AppColors.textSecondary),
              ),
            ),
          ),
        ],
      ),
    );
  }

  // ═══════════════ RESULTS ═══════════════
  Widget _buildResults() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (_identifiedName != null)
          Padding(
            padding: const EdgeInsets.fromLTRB(24, 8, 24, 0),
            child: Row(
              children: [
                const Icon(Icons.check_circle_rounded, color: AppColors.primary, size: 20),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    _identifiedName!,
                    style: const TextStyle(
                      fontWeight: FontWeight.w800,
                      fontSize: 16,
                      color: AppColors.textPrimary,
                    ),
                  ),
                ),
                TextButton(
                  onPressed: () => setState(() {
                    _results = [];
                    _identifiedName = null;
                    _error = null;
                  }),
                  child: const Text('Clear'),
                ),
              ],
            ),
          ),
        const SizedBox(height: 8),
        Expanded(
          child: ListView.builder(
            padding: const EdgeInsets.symmetric(horizontal: 16),
            itemCount: _results.length,
            itemBuilder: (context, index) => _buildFoodResultCard(_results[index]),
          ),
        ),
      ],
    );
  }

  Widget _buildFoodResultCard(dynamic item) {
    final name = item['name'] ?? 'Unknown';
    final calories = (item['calories'] ?? 0).toDouble();
    final protein = (item['protein'] ?? 0).toDouble();
    final carbs = (item['carbs'] ?? 0).toDouble();
    final fats = (item['fats'] ?? 0).toDouble();
    final serving = item['serving_size'] ?? '100g';
    final brand = item['brand'];

    return InkWell(
      onTap: () => _showMealTypePicker(Map<String, dynamic>.from(item)),
      borderRadius: BorderRadius.circular(16),
      child: Card(
        margin: const EdgeInsets.only(bottom: 12),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        elevation: 0,
        color: const Color(0xFFF8FAFC),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Expanded(
                    child: Text(name, style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 16)),
                  ),
                  const Icon(Icons.add_circle_rounded, color: AppColors.primary, size: 24),
                ],
              ),
              if (brand != null)
                Text(brand, style: const TextStyle(color: AppColors.textSecondary, fontSize: 12)),
              const SizedBox(height: 4),
              Text('Serving: $serving', style: const TextStyle(color: AppColors.textMuted, fontSize: 12)),
              const SizedBox(height: 12),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  _buildNutrientChip('${calories.toInt()} kcal', Colors.orange),
                  _buildNutrientChip('P: ${protein.toStringAsFixed(1)}g', AppColors.protein),
                  _buildNutrientChip('C: ${carbs.toStringAsFixed(1)}g', AppColors.carbs),
                  _buildNutrientChip('F: ${fats.toStringAsFixed(1)}g', AppColors.fats),
                ],
              ),
              const SizedBox(height: 8),
              const Text(
                'Tap to log this meal',
                style: TextStyle(color: AppColors.primary, fontSize: 11, fontWeight: FontWeight.w700),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildNutrientChip(String label, Color color) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: color.withOpacity(0.1),
        borderRadius: BorderRadius.circular(8),
      ),
      child: Text(
        label,
        style: TextStyle(color: color, fontWeight: FontWeight.w700, fontSize: 11),
      ),
    );
  }
}
