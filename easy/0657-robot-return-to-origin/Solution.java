class Solution {
    public boolean judgeCircle(String moves) {
        int UD=0,LR=0;//D=0,L=0,R=0;

        for(int i=0;i<moves.length();i++){
            if(moves.charAt(i)=='U'){
                UD+=1;
            }else if(moves.charAt(i)=='D'){
                UD-=1;
            }else if(moves.charAt(i)=='R'){
                LR+=1;
            }else{
                LR-=1;
            }
        }
        // int UD= U-D;
        // int LR= R-L;
        if(UD==0 && LR==0){
            return true;
        }
        return false;
    }
}
