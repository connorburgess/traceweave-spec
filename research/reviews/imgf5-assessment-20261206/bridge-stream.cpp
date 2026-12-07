// Local framed stdin bridge, adapted from research/experiments/pdq-cpp-feasibility/bridge.cpp;
// upstream PDQ core is compiled unchanged. Reads back-to-back TWLUMA1 / TWRGB1 frames (the
// tw-pdq-bridge framing) and writes one JSON line per frame, in the tw-pdq-bridge output form.
#include <pdq/cpp/hashing/pdqhashing.h>
#include <cfenv>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <iomanip>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>
using namespace facebook::pdq::hashing;
uint32_t read32(std::istream& in) {
  unsigned char b[4];
  if (!in.read(reinterpret_cast<char*>(b),4)) throw std::runtime_error("truncated input");
  return uint32_t(b[0]) | (uint32_t(b[1])<<8) | (uint32_t(b[2])<<16) | (uint32_t(b[3])<<24);
}
int main(int argc,char** argv) {
  static_assert(sizeof(float)==4 && std::numeric_limits<float>::is_iec559 && std::numeric_limits<float>::digits==24,"binary32 required");
  if (argc!=1) return 2;
  try {
    if (std::fesetround(FE_TONEAREST)!=0) throw std::runtime_error("rounding setup failed");
    std::istream& in=std::cin;
    char magic[8];
    while (in.read(magic,8)) {
      bool rgb=!std::memcmp(magic,"TWRGB1\0\0",8), luma=!std::memcmp(magic,"TWLUMA1\0",8);
      if (!rgb && !luma) throw std::runtime_error("bad header");
      int cols=read32(in),rows=read32(in);
      if (rows<32 || cols<32 || uint64_t(rows)*uint64_t(cols)>50000000ull) throw std::runtime_error("dimensions outside bridge limits");
      std::vector<float> a(size_t(rows)*cols),b(size_t(rows)*cols);
      if (rgb) {
        std::vector<uint8_t> px(size_t(rows)*cols*3);
        if (!in.read(reinterpret_cast<char*>(px.data()),px.size())) throw std::runtime_error("truncated input");
        fillFloatLumaFromRGB(&px[0],&px[1],&px[2],rows,cols,cols*3,3,a.data());
      } else {
        for(float& v:a) {
          uint32_t bits=read32(in); std::memcpy(&v,&bits,4);
          if (!std::isfinite(v)) throw std::runtime_error("non-finite luma");
        }
      }
      float b64[64][64],b16x64[16][64],b16[16][16],aux[16][16];
      Hash256 hashes[8];int quality=-1;
      bool ok=pdqDihedralHash256esFromFloatLuma(a.data(),b.data(),rows,cols,b64,b16x64,b16,aux,
        &hashes[0],&hashes[1],&hashes[2],&hashes[3],&hashes[4],&hashes[5],&hashes[6],&hashes[7],quality);
      if(!ok) throw std::runtime_error("core refused input");
      const char* names[]={"orig","rot90","rot180","rot270","flipx","flipy","flipp","flipm"};
      std::cout<<"{\"quality\":"<<std::dec<<quality<<",\"hashes\":{";
      for(int j=0;j<8;j++) {
        if(j)std::cout<<",";
        std::cout<<"\""<<names[j]<<"\":\"";
        for(int i=15;i>=0;i--)std::cout<<std::hex<<std::setfill('0')<<std::setw(4)<<hashes[j].w[i];
        std::cout<<"\"";
      }
      std::cout<<"}}"<<std::endl;
    }
    if (!in.eof() || in.gcount()!=0) throw std::runtime_error("truncated frame header");
  } catch(const std::exception& e) {std::cerr<<e.what()<<"\n";return 2;}
}
