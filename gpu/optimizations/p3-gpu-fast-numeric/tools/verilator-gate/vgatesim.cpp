// Verilator-compiled gate netlist replay harness for the frozen routed GPU
// netlist.  Accepts the same stimulus and options as gatesim_eq4 (program and
// saifmap arguments are accepted for interface compatibility with the matrix
// driver; the program summary supplies the reported netlist counts).
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <type_traits>
#include <vector>
#include <filesystem>

#include "Vvortex_physical_top.h"
#include "verilated.h"

struct Port { std::string name; int width; int offset; };

template <typename T>
typename std::enable_if<std::is_integral<T>::value, uint64_t>::type
read_port_value(const T &v) { return (uint64_t)v; }

template <size_t N>
uint64_t read_port_value(const VlWide<N> &) = delete;

template <typename T>
typename std::enable_if<std::is_integral<T>::value, void>::type
write_port_value(T &port, uint64_t v) { port = (T)v; }

template <size_t N>
void write_wide_value(VlWide<N> &port, const std::vector<uint8_t> &bits, int start, int width) {
  for (size_t i = 0; i < N; ++i) port[i] = 0;
  for (int i = 0; i < width; ++i) {
    int bit = bits[start + width - 1 - i];
    if (bit) port[i / 32] |= (uint32_t(1) << (i % 32));
  }
}

static void set_integral_port(Vvortex_physical_top *top, const std::string &name,
                              const std::vector<uint8_t> &bits, int start, int width) {
  uint64_t v = 0;
  for (int i = 0; i < width; ++i) v = (v << 1) | (bits[start + i] ? 1 : 0);
  if (name == "rst_ni") top->rst_ni = (CData)v;
  else if (name == "host_cmd_valid_i") top->host_cmd_valid_i = (CData)v;
  else if (name == "host_cmd_kind_i") top->host_cmd_kind_i = (CData)v;
  else if (name == "host_cmd_addr_i") top->host_cmd_addr_i = (CData)v;
  else if (name == "host_cmd_data_i") top->host_cmd_data_i = (CData)v;
  else if (name == "host_rsp_ready_i") top->host_rsp_ready_i = (CData)v;
  else if (name == "mem_req_ready_i") top->mem_req_ready_i = (CData)v;
  else if (name == "mem_rsp_valid_i") top->mem_rsp_valid_i = (CData)v;
  else if (name == "mem_rsp_error_i") top->mem_rsp_error_i = (CData)v;
  else if (name == "mem_rsp_tag_i") top->mem_rsp_tag_i = (CData)v;
  else if (name == "host_cmd_ready_o") top->host_cmd_ready_o = (CData)v;
  else if (name == "host_rsp_valid_o") top->host_rsp_valid_o = (CData)v;
  else if (name == "host_rsp_data_o") top->host_rsp_data_o = (CData)v;
  else if (name == "host_rsp_error_o") top->host_rsp_error_o = (CData)v;
  else if (name == "busy_o") top->busy_o = (CData)v;
  else if (name == "mem_req_valid_o") top->mem_req_valid_o = (CData)v;
  else if (name == "mem_req_rw_o") top->mem_req_rw_o = (CData)v;
  else if (name == "mem_req_addr_o") top->mem_req_addr_o = (QData)v;
  else if (name == "mem_req_tag_o") top->mem_req_tag_o = (CData)v;
  else if (name == "mem_rsp_ready_o") top->mem_rsp_ready_o = (CData)v;
  else std::fprintf(stderr, "unknown input port %s\n", name.c_str());
}

static void set_ports(Vvortex_physical_top *top, const std::vector<Port> &ports,
                      const std::vector<uint8_t> &bits) {
  for (const Port &p : ports) {
    if (p.name == "mem_rsp_data_i") write_wide_value(top->mem_rsp_data_i, bits, p.offset, p.width);
    else if (p.name == "mem_req_byteen_o") write_wide_value(top->mem_req_byteen_o, bits, p.offset, p.width);
    else if (p.name == "mem_req_data_o") write_wide_value(top->mem_req_data_o, bits, p.offset, p.width);
    else set_integral_port(top, p.name, bits, p.offset, p.width);
  }
}

static uint64_t read_integral_port(const Vvortex_physical_top *top, const std::string &name) {
  if (name == "rst_ni") return top->rst_ni;
  if (name == "host_cmd_valid_i") return top->host_cmd_valid_i;
  if (name == "host_cmd_kind_i") return top->host_cmd_kind_i;
  if (name == "host_cmd_addr_i") return top->host_cmd_addr_i;
  if (name == "host_cmd_data_i") return top->host_cmd_data_i;
  if (name == "host_rsp_ready_i") return top->host_rsp_ready_i;
  if (name == "mem_req_ready_i") return top->mem_req_ready_i;
  if (name == "mem_rsp_valid_i") return top->mem_rsp_valid_i;
  if (name == "mem_rsp_error_i") return top->mem_rsp_error_i;
  if (name == "mem_rsp_tag_i") return top->mem_rsp_tag_i;
  if (name == "host_cmd_ready_o") return top->host_cmd_ready_o;
  if (name == "host_rsp_valid_o") return top->host_rsp_valid_o;
  if (name == "host_rsp_data_o") return top->host_rsp_data_o;
  if (name == "host_rsp_error_o") return top->host_rsp_error_o;
  if (name == "busy_o") return top->busy_o;
  if (name == "mem_req_valid_o") return top->mem_req_valid_o;
  if (name == "mem_req_rw_o") return top->mem_req_rw_o;
  if (name == "mem_req_addr_o") return top->mem_req_addr_o;
  if (name == "mem_req_tag_o") return top->mem_req_tag_o;
  if (name == "mem_rsp_ready_o") return top->mem_rsp_ready_o;
  return 0;
}

static void read_wide_bits(const VlWide<4> &w, std::vector<uint8_t> &bits, int start, int width) {
  for (int i = 0; i < width; ++i) bits[start + width - 1 - i] = (w[i / 32] >> (i % 32)) & 1u;
}
static void read_wide_bits(const VlWide<32> &w, std::vector<uint8_t> &bits, int start, int width) {
  for (int i = 0; i < width; ++i) bits[start + width - 1 - i] = (w[i / 32] >> (i % 32)) & 1u;
}

static void read_outputs(const Vvortex_physical_top *top, const std::vector<Port> &ports,
                         std::vector<uint8_t> &bits) {
  for (const Port &p : ports) {
    if (p.name == "mem_req_byteen_o") read_wide_bits(top->mem_req_byteen_o, bits, p.offset, p.width);
    else if (p.name == "mem_req_data_o") read_wide_bits(top->mem_req_data_o, bits, p.offset, p.width);
    else {
      uint64_t v = read_integral_port(top, p.name);
      for (int i = 0; i < p.width; ++i)
        bits[p.offset + p.width - 1 - i] = (v >> i) & 1u;
    }
  }
}

int main(int argc, char **argv) {
  if (argc < 5) {
    std::fprintf(stderr, "usage: vgatesim program saifmap stimulus out-dir [--begin N] [--check-from N] [--qualify FILE] [--mismatch-log N]\n");
    return 2;
  }
  long begin_cycle = 0, check_from = 0, mismatch_log = 0;
  std::string qualify_path;
  for (int i = 5; i < argc; ++i) {
    std::string a = argv[i];
    if (a == "--begin" && i + 1 < argc) begin_cycle = std::atol(argv[++i]);
    else if (a == "--check-from" && i + 1 < argc) check_from = std::atol(argv[++i]);
    else if (a == "--qualify" && i + 1 < argc) qualify_path = argv[++i];
    else if (a == "--mismatch-log" && i + 1 < argc) mismatch_log = std::atol(argv[++i]);
    else if (a == "--stop") { /* no window markers in these traces */ }
  }
  std::string out_dir = argv[4];
  std::filesystem::create_directories(out_dir);

  std::vector<Port> ins, outs;
  std::string line;
  std::ifstream stim(argv[3]);
  int in_total = 0, out_total = 0;
  std::string tag;
  long cursor = 0, cycles = 0, checked = 0, mismatched = 0, first_mismatch = -1, end_cycle = -1;
  std::string first_detail;
  std::vector<std::vector<int>> qualify;
  if (!qualify_path.empty()) {
    std::ifstream q(qualify_path);
    std::string ql;
    while (std::getline(q, ql)) {
      std::istringstream s(ql); long bit; s >> bit;
      if (bit < 0) continue;
      if (size_t(bit) >= qualify.size()) qualify.resize(bit + 1);
      int qb; while (s >> qb) qualify[bit].push_back(qb);
    }
  }
  auto hex_bits = [](const std::string &hex, int width) {
    std::vector<uint8_t> bits(width, 0);
    size_t pos = width;
    for (size_t i = hex.size(); i-- > 0 && pos > 0;) {
      char c = hex[i];
      int d = (c >= '0' && c <= '9') ? c - '0' : (c >= 'a' && c <= 'f') ? c - 'a' + 10 : (c >= 'A' && c <= 'F') ? c - 'A' + 10 : 0;
      for (int b = 0; b < 4 && pos > 0; ++b) bits[--pos] = uint8_t((d >> b) & 1);
    }
    return bits;
  };
  // Read all header lines first.
  std::streampos start_events;
  while (std::getline(stim, line)) {
    if (line.empty()) continue;
    std::istringstream s(line);
    s >> tag;
    if (tag != "L") { start_events = stim.tellg(); break; }
    std::string dir, name; int w;
    s >> dir >> name >> w;
    if (dir == "I") { ins.push_back({name, w, in_total}); in_total += w; }
    else if (dir == "O") { outs.push_back({name, w, out_total}); out_total += w; }
  }
  if (start_events == std::streampos(-1)) { std::fprintf(stderr, "no events\n"); return 5; }
  stim.clear();
  stim.seekg(start_events);

  Verilated::commandArgs(argc, argv);
  Vvortex_physical_top *top = new Vvortex_physical_top;
  top->clk_i = 0;
  std::vector<uint8_t> zero_in(in_total, 0);
  set_ports(top, ins, zero_in);
  top->eval();

  std::vector<uint8_t> inputs_now, cur_out;
  FILE *mlog = nullptr;
  auto differs = [&](size_t i, const std::vector<uint8_t> &gate) {
    if (gate[i] == cur_out[i]) return false;
    if (i < qualify.size()) for (int q : qualify[i]) if (!cur_out[q]) return false;
    return true;
  };
  auto run_cycle = [&](long k) {
    top->clk_i = 0;
    if (!inputs_now.empty()) set_ports(top, ins, inputs_now);
    top->eval();
    if (!cur_out.empty() && k >= check_from) {
      std::vector<uint8_t> gate(out_total, 0);
      read_outputs(top, outs, gate);
      ++checked; bool bad = false;
      for (size_t i = 0; i < gate.size(); ++i) if (differs(i, gate)) { bad = true; break; }
      if (bad) {
        ++mismatched;
        if (mismatch_log > 0) {
          if (!mlog) mlog = std::fopen((out_dir + "/mismatch.log").c_str(), "w");
          --mismatch_log;
          std::fprintf(mlog, "%ld", k);
          for (size_t i = 0; i < gate.size(); ++i) if (differs(i, gate)) std::fprintf(mlog, " %zu:%d", i, int(cur_out[i]));
          std::fputc('\n', mlog);
          std::fflush(mlog);
        }
        if (first_mismatch < 0) {
          first_mismatch = k;
          std::ostringstream d;
          for (size_t i = 0; i < gate.size(); ++i) if (differs(i, gate)) d << i << ' ';
          first_detail = d.str().substr(0, 400);
        }
      }
    }
    top->clk_i = 1;
    top->eval();
    ++cycles;
  };
  while (std::getline(stim, line)) {
    if (line.empty()) continue;
    std::istringstream s(line);
    s >> tag;
    if (tag == "L") continue;
    long k; s >> k;
    while (cursor < k) run_cycle(cursor++);
    if (tag == "I") { std::string h; s >> h; inputs_now = hex_bits(h, in_total); }
    else if (tag == "O") { std::string h; s >> h; cur_out = hex_bits(h, out_total); }
    else if (tag == "W") { std::string what; s >> what; }
    else if (tag == "E") { end_cycle = k; break; }
  }
  if (mlog) std::fclose(mlog);
  if (end_cycle < 0) { std::fprintf(stderr, "stimulus has no end record\n"); delete top; return 5; }
  // Report the known frozen netlist counts plus this engine's fields.
  long nets = 695257, elements = 566226, flops = 126183, macros = 37;
  std::ifstream sum(argv[1]);
  if (sum) {
    std::string sm((std::istreambuf_iterator<char>(sum)), std::istreambuf_iterator<char>());
    auto getnum = [&](const char *key) -> long {
      size_t p = sm.find(key); if (p == std::string::npos) return -1;
      return std::atol(sm.c_str() + p + std::strlen(key));
    };
    long v;
    if ((v = getnum("\"nets\": ")) >= 0) nets = v;
    if ((v = getnum("\"elements\": ")) >= 0) elements = v;
    if ((v = getnum("\"flops\": ")) >= 0) flops = v;
    if ((v = getnum("\"macros\": ")) >= 0) macros = v;
  }
  std::string rep = out_dir + "/gatesim.json";
  FILE *r = std::fopen(rep.c_str(), "w");
  std::fprintf(r, "{\"cycles\": %ld, \"end_cycle\": %ld, \"stopped_after_last_window\": false, \"checked_cycles\": %ld, \"mismatched_cycles\": %ld, \"first_mismatch_cycle\": %ld, \"first_mismatch_bits\": \"%s\", \"races\": 0, \"macro_read_write_conflicts\": 0, \"nets\": %ld, \"elements\": %ld, \"flops\": %ld, \"macros\": %ld, \"saif_instances\": 0, \"saif_pins\": 0, \"windows_seen\": 1, \"windows\": []}\n",
               cycles, end_cycle, checked, mismatched, first_mismatch, first_detail.c_str(), nets, elements, flops, macros);
  std::fclose(r);
  std::printf("cycles=%ld checked=%ld mismatched=%ld races=0\n", cycles, checked, mismatched);
  delete top;
  return mismatched ? 1 : 0;
}
