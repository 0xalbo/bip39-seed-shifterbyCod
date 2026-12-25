import jsQR from 'jsqr';
import {InputError} from './decode.js';

export async function importFile(file, image) {
  if (!file.size) throw new InputError('That file is empty.');
  if (!image) {
    if (file.size>8192 || !/\.(txt|json)$/i.test(file.name)) throw new InputError('Open a signed .json or .txt export up to 8 KB.');
    return new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer());
  }
  if (file.size>20971520 || !['image/png','image/jpeg'].includes(file.type)) throw new InputError('Choose a PNG or JPEG up to 20 MB.');
  const bytes = new Uint8Array(await file.slice(0,8).arrayBuffer());
  if (!(bytes[0]===255 && bytes[1]===216 && bytes[2]===255) &&
      ![137,80,78,71,13,10,26,10].every((v,i)=>v===bytes[i])) throw new InputError('Open a PNG or JPEG of the final signed QR.');
  const bitmap = await createImageBitmap(file);
  try {
    if (bitmap.width*bitmap.height>50331648) throw new InputError('Use a smaller crop of only the final QR.');
    const longest=Math.max(bitmap.width,bitmap.height);
    let code=null;
    // A small copy first. A large photo gets a second look at more detail.
    for (const size of [1400,2400]) {
      const scale=Math.min(1,size/longest);
      const tile=document.createElement('canvas');
      tile.width=Math.max(1,Math.round(bitmap.width*scale));
      tile.height=Math.max(1,Math.round(bitmap.height*scale));
      const ctx=tile.getContext('2d',{willReadFrequently:true});
      ctx.imageSmoothingQuality='high';
      ctx.fillStyle='#ffffff';
      ctx.fillRect(0,0,tile.width,tile.height);
      ctx.drawImage(bitmap,0,0,tile.width,tile.height);
      const pixels=ctx.getImageData(0,0,tile.width,tile.height);
      code=jsQR(pixels.data,tile.width,tile.height);
      if (code || longest<=size) break;
    }
    if (!code || !/^0x[0-9a-f]+$/i.test(code.data)) throw new InputError('Use a clear image of “Show signed QR” on the final offline screen. A Keystone response QR is incomplete.');
    return code.data;
  } finally { bitmap.close(); }
}
