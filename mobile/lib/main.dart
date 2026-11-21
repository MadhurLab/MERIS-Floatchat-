import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

void main() {
  runApp(const MerisApp());
}

class MerisApp extends StatelessWidget {
  const MerisApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      title: 'MERIS',
      theme: ThemeData(
        brightness: Brightness.dark,
        scaffoldBackgroundColor: const Color(0xFF07131F),
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFF42D9FF),
          brightness: Brightness.dark,
        ),
        fontFamily: 'Roboto',
        useMaterial3: true,
      ),
      home: const MerisHome(),
    );
  }
}

class MerisHome extends StatefulWidget {
  const MerisHome({super.key});

  @override
  State<MerisHome> createState() => _MerisHomeState();
}

class _MerisHomeState extends State<MerisHome> {
  int _selectedIndex = 0;
  bool _isLoading = false;
  String? _queryResult;
  String? _queryError;

  Widget _buildQueryLoading() {
  return Container(
    width: double.infinity,
    padding: const EdgeInsets.all(18),
    decoration: BoxDecoration(
      color: const Color(0xFF0C1E2C),
      borderRadius: BorderRadius.circular(20),
      border: Border.all(
        color: const Color(0xFF183445),
      ),
    ),
    child: const Row(
      children: [
        SizedBox(
          width: 20,
          height: 20,
          child: CircularProgressIndicator(
            strokeWidth: 2,
          ),
        ),
        SizedBox(width: 14),
        Expanded(
          child: Text(
            'MERIS is analyzing your ocean query...',
            style: TextStyle(
              fontSize: 14,
              color: Color(0xFFB9D6E5),
            ),
          ),
        ),
      ],
    ),
  );
}

Widget _buildQueryError() {
  return Container(
    width: double.infinity,
    padding: const EdgeInsets.all(18),
    decoration: BoxDecoration(
      color: const Color(0xFF321A22),
      borderRadius: BorderRadius.circular(20),
      border: Border.all(
        color: const Color(0xFFFF5470),
      ),
    ),
    child: Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Icon(
          Icons.error_outline_rounded,
          color: Color(0xFFFF7188),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: Text(
            _queryError!,
            style: const TextStyle(
              fontSize: 13,
              color: Color(0xFFFFC5CE),
            ),
          ),
        ),
      ],
    ),
  );
}

Widget _buildQueryResult() {
  return Container(
    width: double.infinity,
    padding: const EdgeInsets.all(20),
    decoration: BoxDecoration(
      gradient: const LinearGradient(
        colors: [
          Color(0xFF102D40),
          Color(0xFF0C1E2C),
        ],
      ),
      borderRadius: BorderRadius.circular(22),
      border: Border.all(
        color: const Color(0xFF1D485D),
      ),
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Container(
              width: 38,
              height: 38,
              decoration: BoxDecoration(
                color: const Color(0xFF153F54),
                borderRadius: BorderRadius.circular(12),
              ),
              child: const Icon(
                Icons.auto_awesome_rounded,
                color: Color(0xFF42D9FF),
                size: 20,
              ),
            ),
            const SizedBox(width: 12),
            const Expanded(
              child: Text(
                'MERIS Result',
                style: TextStyle(
                  fontSize: 16,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ),
            IconButton(
              onPressed: () {
                setState(() {
                  _queryResult = null;
                });
              },
              icon: const Icon(
                Icons.close_rounded,
                size: 20,
              ),
            ),
          ],
        ),
        const SizedBox(height: 16),
        SelectableText(
          _queryResult!,
          style: const TextStyle(
            fontSize: 14,
            height: 1.55,
            color: Color(0xFFD4E5ED),
          ),
        ),
      ],
    ),
  );
}

  final TextEditingController _queryController = TextEditingController();

  final List<String> _history = [];

  void _toggleVoice() {
    setState(() {
      _listening = !_listening;
    });
  }

Future<void> _submitQuery(String query) async {
  final cleaned = query.trim();

  if (cleaned.isEmpty || _isLoading) {
    return;
  }

  setState(() {
    _isLoading = true;
    _queryResult = null;
    _queryError = null;
    _history.insert(0, cleaned);
    _queryController.clear();
  });

  try {
    // Android Emulator -> Windows host machine.
    final uri = Uri.parse('http://10.0.2.2:8000/api/query');

    final response = await http
        .post(
          uri,
          headers: {
            'Content-Type': 'application/json',
          },
          body: jsonEncode({
            'message': cleaned,
          }),
        )
        .timeout(const Duration(seconds: 60));

    final decoded = jsonDecode(response.body);

    if (response.statusCode < 200 || response.statusCode >= 300) {
      String message = 'MERIS returned HTTP ${response.statusCode}.';

      if (decoded is Map && decoded['detail'] != null) {
        message = decoded['detail'].toString();
      }

      throw Exception(message);
    }

    String answer;

    if (decoded is String) {
      answer = decoded;
    } else if (decoded is Map && decoded['message'] is String) {
      answer = decoded['message'] as String;
    } else {
      answer = const JsonEncoder.withIndent('  ').convert(decoded);
    }

    setState(() {
      _queryResult = answer;
    });
  } catch (e) {
    setState(() {
      _queryError = e.toString().replaceFirst('Exception: ', '');
    });
  } finally {
    if (mounted) {
      setState(() {
        _isLoading = false;
      });
    }
  }
}

  void _useSuggestion(String query) {
    _queryController.text = query;
    _submitQuery(query);
  }

  @override
  void dispose() {
    _queryController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final pages = [_buildHome(), _buildExplore(), _buildHistory()];

    return Scaffold(
      body: SafeArea(child: pages[_selectedIndex]),
      bottomNavigationBar: _buildBottomNavigation(),
    );
  }

  // ------------------------------------------------------------
  // HOME
  // ------------------------------------------------------------

  Widget _buildHome() {
    return SingleChildScrollView(
      padding: const EdgeInsets.fromLTRB(20, 22, 20, 30),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _buildHeader(),

          const SizedBox(height: 36),

          const Text(
            'Good evening, explorer.',
            style: TextStyle(
              fontSize: 27,
              fontWeight: FontWeight.w700,
              letterSpacing: -0.7,
            ),
          ),

          const SizedBox(height: 8),

          Text(
            'Ask MERIS about the ocean.',
            style: TextStyle(
              fontSize: 15,
              color: Colors.white.withValues(alpha: 0.55),
            ),
          ),

          const SizedBox(height: 24),

          _buildQueryBox(),

           const SizedBox(height: 16),

           if (_isLoading)
          _buildQueryLoading(),

           if (_queryError != null)
          _buildQueryError(),

           if (_queryResult != null)
          _buildQueryResult(),

          const SizedBox(height: 32),

          _buildSectionTitle('Suggested'),

          const SizedBox(height: 14),

          Row(
            children: [
              Expanded(
                child: _buildSuggestionCard(
                  icon: Icons.thermostat_rounded,
                  title: 'Temperature',
                  subtitle: 'Explore thermal data',
                  query: 'Show ocean temperature data',
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: _buildSuggestionCard(
                  icon: Icons.water_drop_rounded,
                  title: 'Salinity',
                  subtitle: 'Explore salinity data',
                  query: 'Show ocean salinity data',
                ),
              ),
            ],
          ),

          const SizedBox(height: 14),

          _buildLargeAction(
            icon: Icons.public_rounded,
            title: 'Explore ocean floats',
            subtitle: 'View platforms and measurements',
            onTap: () {
              setState(() {
                _selectedIndex = 1;
              });
            },
          ),

          const SizedBox(height: 28),

          _buildSectionTitle('MERIS capabilities'),

          const SizedBox(height: 14),

          _buildCapability(
            Icons.psychology_rounded,
            'Natural language queries',
            'Ask questions instead of writing SQL.',
          ),

          _buildCapability(
            Icons.map_rounded,
            'Ocean exploration',
            'Discover floats, regions and measurements.',
          ),

          _buildCapability(
            Icons.analytics_rounded,
            'Scientific analysis',
            'Explore temperature, salinity and other variables.',
          ),
        ],
      ),
    );
  }

  Widget _buildHeader() {
    return Row(
      children: [
        Container(
          width: 44,
          height: 44,
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(14),
            gradient: const LinearGradient(
              colors: [Color(0xFF42D9FF), Color(0xFF3478FF)],
            ),
          ),
          child: const Icon(Icons.waves_rounded, color: Colors.white, size: 25),
        ),

        const SizedBox(width: 12),

        const Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'MERIS',
              style: TextStyle(
                fontSize: 20,
                fontWeight: FontWeight.w800,
                letterSpacing: 1.4,
              ),
            ),
            Text(
              'Ocean Intelligence',
              style: TextStyle(fontSize: 11, color: Color(0xFF7E9AAC)),
            ),
          ],
        ),

        const Spacer(),

        Container(
          width: 42,
          height: 42,
          decoration: BoxDecoration(
            color: const Color(0xFF102331),
            borderRadius: BorderRadius.circular(14),
          ),
          child: IconButton(
            onPressed: () {},
            icon: const Icon(Icons.settings_outlined, size: 20),
          ),
        ),
      ],
    );
  }

  // ------------------------------------------------------------
  // QUERY BOX
  // ------------------------------------------------------------

 Widget _buildQueryBox() {
  return AnimatedContainer(
    duration: const Duration(milliseconds: 250),
    padding: const EdgeInsets.all(18),
    decoration: BoxDecoration(
      color: const Color(0xFF0C1E2C),
      borderRadius: BorderRadius.circular(24),
      border: Border.all(
        color: _listening
            ? const Color(0xFF42D9FF)
            : const Color(0xFF183445),
        width: _listening ? 1.5 : 1,
      ),
      boxShadow: [
        BoxShadow(
          color: Colors.black.withValues(alpha: 0.18),
          blurRadius: 20,
          offset: const Offset(0, 10),
        ),
      ],
    ),
    child: Column(
      children: [
        Row(
          crossAxisAlignment: CrossAxisAlignment.end,
          children: [
            Expanded(
              child: TextField(
                controller: _queryController,
                minLines: 1,
                maxLines: 4,
                style: const TextStyle(
                  fontSize: 16,
                  height: 1.4,
                ),
                decoration: const InputDecoration(
                  border: InputBorder.none,
                  hintText: 'Ask MERIS anything...',
                  hintStyle: TextStyle(
                    color: Color(0xFF668091),
                  ),
                ),
                onSubmitted: _submitQuery,
              ),
            ),

            const SizedBox(width: 10),

            // SEND + MICROPHONE BUTTONS
            Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                // SEND
                GestureDetector(
                  onTap: () {
                    final text = _queryController.text.trim();

                    if (text.isNotEmpty) {
                      _submitQuery(text);
                    }
                  },
                  child: Container(
                    width: 48,
                    height: 48,
                    decoration: const BoxDecoration(
                      shape: BoxShape.circle,
                      gradient: LinearGradient(
                        colors: [
                          Color(0xFF42D9FF),
                          Color(0xFF3478FF),
                        ],
                      ),
                    ),
                    child: const Icon(
                      Icons.arrow_upward_rounded,
                      color: Colors.white,
                    ),
                  ),
                ),

                const SizedBox(width: 8),

                // MICROPHONE
                GestureDetector(
                  onTap: _toggleVoice,
                  child: AnimatedContainer(
                    duration: const Duration(milliseconds: 200),
                    width: 48,
                    height: 48,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      gradient: _listening
                          ? const LinearGradient(
                              colors: [
                                Color(0xFFFF5470),
                                Color(0xFFFF8A5B),
                              ],
                            )
                          : const LinearGradient(
                              colors: [
                                Color(0xFF42D9FF),
                                Color(0xFF3478FF),
                              ],
                            ),
                    ),
                    child: Icon(
                      _listening
                          ? Icons.stop_rounded
                          : Icons.mic_rounded,
                      color: Colors.white,
                    ),
                  ),
                ),
              ],
            ),
          ],
        ),

        if (_listening) ...[
          const SizedBox(height: 14),

          Row(
            children: [
              Container(
                width: 8,
                height: 8,
                decoration: const BoxDecoration(
                  color: Color(0xFFFF5470),
                  shape: BoxShape.circle,
                ),
              ),
              const SizedBox(width: 8),
              const Text(
                'Listening...',
                style: TextStyle(
                  color: Color(0xFF9FB7C5),
                  fontSize: 13,
                ),
              ),
            ],
          ),
        ],
      ],
    ),
  );
}
  // ------------------------------------------------------------
  // SUGGESTIONS
  // ------------------------------------------------------------

  Widget _buildSuggestionCard({
    required IconData icon,
    required String title,
    required String subtitle,
    required String query,
  }) {
    return GestureDetector(
      onTap: () => _useSuggestion(query),
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: const Color(0xFF0C1E2C),
          borderRadius: BorderRadius.circular(20),
          border: Border.all(color: const Color(0xFF183445)),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Container(
              width: 38,
              height: 38,
              decoration: BoxDecoration(
                color: const Color(0xFF123548),
                borderRadius: BorderRadius.circular(12),
              ),
              child: Icon(icon, color: const Color(0xFF42D9FF), size: 21),
            ),

            const SizedBox(height: 16),

            Text(
              title,
              style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 15),
            ),

            const SizedBox(height: 4),

            Text(
              subtitle,
              style: const TextStyle(color: Color(0xFF718B9B), fontSize: 11),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildLargeAction({
    required IconData icon,
    required String title,
    required String subtitle,
    required VoidCallback onTap,
  }) {
    return GestureDetector(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.all(18),
        decoration: BoxDecoration(
          gradient: const LinearGradient(
            colors: [Color(0xFF102D40), Color(0xFF0C1E2C)],
          ),
          borderRadius: BorderRadius.circular(20),
          border: Border.all(color: const Color(0xFF1D485D)),
        ),
        child: Row(
          children: [
            Container(
              width: 48,
              height: 48,
              decoration: BoxDecoration(
                color: const Color(0xFF153F54),
                borderRadius: BorderRadius.circular(15),
              ),
              child: Icon(icon, color: const Color(0xFF42D9FF)),
            ),

            const SizedBox(width: 15),

            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    style: const TextStyle(
                      fontWeight: FontWeight.w700,
                      fontSize: 15,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    subtitle,
                    style: const TextStyle(
                      color: Color(0xFF718B9B),
                      fontSize: 12,
                    ),
                  ),
                ],
              ),
            ),

            const Icon(
              Icons.arrow_forward_ios_rounded,
              size: 15,
              color: Color(0xFF648192),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildCapability(IconData icon, String title, String subtitle) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 16),
      child: Row(
        children: [
          Icon(icon, size: 20, color: const Color(0xFF42D9FF)),
          const SizedBox(width: 14),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: const TextStyle(
                    fontSize: 14,
                    fontWeight: FontWeight.w600,
                  ),
                ),
                const SizedBox(height: 3),
                Text(
                  subtitle,
                  style: const TextStyle(
                    fontSize: 12,
                    color: Color(0xFF6F8796),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildSectionTitle(String title) {
    return Text(
      title,
      style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w700),
    );
  }

  // ------------------------------------------------------------
  // EXPLORE
  // ------------------------------------------------------------

  Widget _buildExplore() {
    return SingleChildScrollView(
      padding: const EdgeInsets.fromLTRB(20, 22, 20, 30),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _buildHeader(),

          const SizedBox(height: 35),

          const Text(
            'Explore',
            style: TextStyle(fontSize: 29, fontWeight: FontWeight.w800),
          ),

          const SizedBox(height: 8),

          const Text(
            'Discover the ocean through MERIS.',
            style: TextStyle(color: Color(0xFF718B9B)),
          ),

          const SizedBox(height: 25),

          _buildExploreCard(
            Icons.map_rounded,
            'Ocean Map',
            'Explore Argo floats and ocean regions.',
          ),

          _buildExploreCard(
            Icons.thermostat_rounded,
            'Temperature',
            'Analyze temperature measurements.',
          ),

          _buildExploreCard(
            Icons.water_drop_rounded,
            'Salinity',
            'Explore salinity observations.',
          ),

          _buildExploreCard(
            Icons.air_rounded,
            'Oxygen',
            'Investigate dissolved oxygen measurements.',
          ),
        ],
      ),
    );
  }

  Widget _buildExploreCard(IconData icon, String title, String subtitle) {
    return Container(
      margin: const EdgeInsets.only(bottom: 14),
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        color: const Color(0xFF0C1E2C),
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: const Color(0xFF183445)),
      ),
      child: Row(
        children: [
          Container(
            width: 48,
            height: 48,
            decoration: BoxDecoration(
              color: const Color(0xFF123548),
              borderRadius: BorderRadius.circular(15),
            ),
            child: Icon(icon, color: const Color(0xFF42D9FF)),
          ),

          const SizedBox(width: 15),

          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: const TextStyle(
                    fontSize: 15,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 5),
                Text(
                  subtitle,
                  style: const TextStyle(
                    color: Color(0xFF718B9B),
                    fontSize: 12,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  // ------------------------------------------------------------
  // HISTORY
  // ------------------------------------------------------------

  Widget _buildHistory() {
    return Padding(
      padding: const EdgeInsets.fromLTRB(20, 22, 20, 30),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _buildHeader(),

          const SizedBox(height: 35),

          const Text(
            'History',
            style: TextStyle(fontSize: 29, fontWeight: FontWeight.w800),
          ),

          const SizedBox(height: 8),

          const Text(
            'Your recent MERIS queries.',
            style: TextStyle(color: Color(0xFF718B9B)),
          ),

          const SizedBox(height: 25),

          if (_history.isEmpty)
            Expanded(
              child: Center(
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Icon(
                      Icons.history_rounded,
                      size: 52,
                      color: Colors.white.withValues(alpha: 0.18),
                    ),
                    const SizedBox(height: 14),
                    const Text(
                      'No queries yet',
                      style: TextStyle(
                        fontSize: 16,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                    const SizedBox(height: 6),
                    const Text(
                      'Ask MERIS something to get started.',
                      style: TextStyle(color: Color(0xFF718B9B), fontSize: 12),
                    ),
                  ],
                ),
              ),
            )
          else
            Expanded(
              child: ListView.builder(
                itemCount: _history.length,
                itemBuilder: (context, index) {
                  return Container(
                    margin: const EdgeInsets.only(bottom: 10),
                    padding: const EdgeInsets.all(16),
                    decoration: BoxDecoration(
                      color: const Color(0xFF0C1E2C),
                      borderRadius: BorderRadius.circular(16),
                    ),
                    child: Row(
                      children: [
                        const Icon(
                          Icons.chat_bubble_outline_rounded,
                          size: 19,
                          color: Color(0xFF42D9FF),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: Text(
                            _history[index],
                            style: const TextStyle(fontSize: 13),
                          ),
                        ),
                      ],
                    ),
                  );
                },
              ),
            ),
        ],
      ),
    );
  }

  // ------------------------------------------------------------
  // NAVIGATION
  // ------------------------------------------------------------

  Widget _buildBottomNavigation() {
    return NavigationBar(
      selectedIndex: _selectedIndex,
      onDestinationSelected: (index) {
        setState(() {
          _selectedIndex = index;
        });
      },
      backgroundColor: const Color(0xFF081722),
      indicatorColor: const Color(0xFF123C4D),
      destinations: const [
        NavigationDestination(
          icon: Icon(Icons.home_outlined),
          selectedIcon: Icon(Icons.home_rounded),
          label: 'Home',
        ),
        NavigationDestination(
          icon: Icon(Icons.explore_outlined),
          selectedIcon: Icon(Icons.explore_rounded),
          label: 'Explore',
        ),
        NavigationDestination(
          icon: Icon(Icons.history_outlined),
          selectedIcon: Icon(Icons.history_rounded),
          label: 'History',
        ),
      ],
    );
  }
}
